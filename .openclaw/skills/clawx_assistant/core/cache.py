# -*- coding: utf-8 -*-
"""
ClawX Core - L4: Caching System (v2.0 - Week 21: 产品化)
Provides configurable memoization for read-only/idempotent commands.

Week 21 Day 4 升级:
- Cache key 规则化：command_name + safe_args_hash + safe_context_hash
- Context 只保留影响结果的字段（cwd/mode/confirmed）
- 排除不影响结果字段（trace_id/duration/timestamp）
- TTL 和可缓存命令列表从配置文件读取
- 返回完整缓存元信息（hit/age/ttl）
- 支持按命令自定义策略
"""

import time
import hashlib
import json
from typing import Dict, Any, Optional, Tuple


class CacheManager:
    """
    可配置的内存缓存管理器
    
    Week 21 Day 4 职责:
    - 管理命令输出缓存
    - 提供标准化的 key 生成规则
    - 支持配置驱动的 TTL 和命令白名单
    - 统计缓存命中/未命中
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        初始化缓存管理器
        
        Args:
            config: 缓存配置字典（从 system_config.yaml 读取）
                    格式：
                    {
                        'enabled': True,
                        'default_ttl': 15,
                        'max_entries': 1000,
                        'commands': {
                            'git_status_handler': {'ttl': 10, 'enabled': True},
                            ...
                        }
                    }
        """
        self.config = config or {}
        
        self.enabled = self.config.get('enabled', True)
        self.default_ttl = self.config.get('default_ttl', 15)
        self.max_entries = self.config.get('max_entries', 1000)
        
        self._cache: Dict[str, Dict[str, Any]] = {}
        
        # 命令级别配置
        self.commands_config = self.config.get('commands', {})
        
        # Week 21 Day 5 修复: 缓存命中/未命中计数器
        self._stats = {
            'total_hits': 0,
            'total_misses': 0,
            'total_requests': 0,
        }
        
        # 默认可缓存命令（向后兼容，优先使用配置）
        self._default_cacheable_commands = {
            'git_status_handler': {'ttl': 10, 'enabled': True},
            'find_files_handler': {'ttl': 30, 'enabled': True},
            'disk_usage': {'ttl': 60, 'enabled': True},
            'env_check': {'ttl': 60, 'enabled': True},
            'network_diag': {'ttl': 15, 'enabled': True},
            'usage_stats': {'ttl': 30, 'enabled': True},
            'read_file': {'ttl': 60, 'enabled': True},
        }

    def _get_command_config(self, command_name: str) -> Dict:
        """
        获取命令的缓存配置
        
        优先级：
        1. 配置文件中的命令配置
        2. 默认可缓存命令配置
        3. 全局默认配置
        """
        if command_name in self.commands_config:
            cmd_config = self.commands_config[command_name]
            return {
                'ttl': cmd_config.get('ttl', self.default_ttl),
                'enabled': cmd_config.get('enabled', True),
            }
        
        if command_name in self._default_cacheable_commands:
            return self._default_cacheable_commands[command_name]
        
        return {'ttl': self.default_ttl, 'enabled': False}

    def _generate_key(self, command_name: str, args: Dict, context: Dict) -> str:
        """
        生成标准化缓存键（Week 21 Day 4 升级版）
        
        Key 组成：
        - command_name: 命令名称
        - safe_args_hash: 安全参数哈希（排除 volatile 字段）
        - safe_context_hash: 安全上下文哈希（只包含影响结果的字段）
        
        Context 中参与 hash 的字段：
        - cwd: 工作目录（影响文件操作结果）
        - mode: 执行模式（可能影响输出格式）
        - confirmed: 确认状态（影响危险命令执行）
        
        Context 中不参与 hash 的字段：
        - trace_id: 每次调用唯一，不应影响缓存
        - duration_ms: 执行时间，是结果而非输入
        - timestamp: 时间戳，同上
        
        Args:
            command_name: 命令名称
            args: 命令参数字典
            context: 执行上下文字典
            
        Returns:
            str: MD5 哈希键
        """
        # 过滤 args 中的 volatile 字段
        safe_args = {k: v for k, v in args.items() 
                     if k not in ['trace_id', 'duration', 'timestamp']}
        
        # 只保留影响结果的 context 字段
        safe_context = {}
        if context and isinstance(context, dict):
            relevant_fields = ['cwd', 'mode', 'confirmed']
            for field in relevant_fields:
                if field in context:
                    safe_context[field] = context[field]

        data = {
            'cmd': command_name,
            'args': safe_args,
            'ctx': safe_context
        }
        
        serialized = json.dumps(data, sort_keys=True, default=str)
        return hashlib.md5(serialized.encode('utf-8')).hexdigest()

    def get(self, command_name: str, args: Optional[Dict] = None, 
            context: Optional[Dict] = None) -> Tuple[Optional[Any], Dict]:
        """
        获取缓存结果（Week 21 Day 4 升级版）
        
        Args:
            command_name: 命令名称
            args: 命令参数字典
            context: 执行上下文字典
            
        Returns:
            Tuple[Optional[Any], Dict]: 
                - 缓存结果（如果存在且有效），否则 None
                - 缓存元信息字典：
                  {
                    'cache_hit': bool,           # 是否命中
                    'cache_age_ms': int|None,     # 缓存年龄（毫秒）
                    'cache_ttl_ms': int|None,     # 缓存 TTL（毫秒）
                    'cache_enabled': bool,        # 该命令是否启用缓存
                  }
        """
        meta = {
            'cache_hit': False,
            'cache_age_ms': None,
            'cache_ttl_ms': None,
            'cache_enabled': False,
        }
        
        if not self.enabled:
            return None, meta
            
        cmd_config = self._get_command_config(command_name)
        
        if not cmd_config['enabled']:
            return None, meta
            
        meta['cache_enabled'] = True
        meta['cache_ttl_ms'] = cmd_config['ttl'] * 1000  # 转换为毫秒
        
        key = self._generate_key(command_name, args or {}, context or {})
        entry = self._cache.get(key)
        
        if entry:
            age_seconds = time.time() - entry['timestamp']
            ttl_seconds = cmd_config['ttl']
            
            if age_seconds < ttl_seconds:
                age_ms = int(age_seconds * 1000)
                
                meta['cache_hit'] = True
                meta['cache_age_ms'] = age_ms
                
                # Week 21 Day 5 修复: 更新命中计数
                self._stats['total_hits'] += 1
                self._stats['total_requests'] += 1
                
                print(f"📦 [Cache Hit] {command_name} (age: {age_ms}ms, ttl: {meta['cache_ttl_ms']}ms)")
                return entry['result'], meta
            else:
                del self._cache[key]
        
        # Week 21 Day 5 修复: 更新未命中计数（只在启用缓存时统计）
        if cmd_config['enabled']:
            self._stats['total_misses'] += 1
            self._stats['total_requests'] += 1
                
        return None, meta

    def set(self, command_name: str, result: Any, 
            args: Optional[Dict] = None, context: Optional[Dict] = None) -> bool:
        """
        存储结果到缓存（Week 21 Day 4 升级版）
        
        Args:
            command_name: 命令名称
            result: 执行结果
            args: 命令参数字典
            context: 执行上下文字典
            
        Returns:
            bool: 是否成功存储
        """
        if not self.enabled:
            return False
            
        cmd_config = self._get_command_config(command_name)
        
        if not cmd_config['enabled']:
            return False
            
        # 不缓存明确的错误结果（但允许部分失败场景）
        if isinstance(result, dict):
            success = result.get('success')
            error_code = result.get('error_code')
            
            # 只在以下情况不缓存：
            # 1. success 明确为 False 且有 error_code
            # 2. 错误码属于严重错误（参数非法/未确认/命令不存在/超时）
            critical_errors = {1001, 2003, 3001, 4002}
            
            if success is False and error_code in critical_errors:
                return False
        
        # 检查缓存容量限制
        if len(self._cache) >= self.max_entries:
            # 清理最旧的条目（简单的 LRU 策略）
            oldest_key = min(self._cache.keys(), 
                           key=lambda k: self._cache[k]['timestamp'])
            del self._cache[oldest_key]
        
        key = self._generate_key(command_name, args or {}, context or {})
        self._cache[key] = {
            'timestamp': time.time(),
            'result': result,
            'command_name': command_name,
        }
        
        print(f"💾 [Cache Set] {command_name} (key: {key[:8]}...)")
        return True

    def invalidate(self, command_name: str = None) -> int:
        """
        使缓存失效
        
        Args:
            command_name: 命令名称（如果为 None 则清空全部）
            
        Returns:
            int: 清理的条目数
        """
        if command_name:
            keys_to_remove = [k for k, v in self._cache.items() 
                            if v.get('command_name') == command_name]
            count = len(keys_to_remove)
            for k in keys_to_remove:
                del self._cache[k]
            print(f"🗑️ [Cache Invalidated] {command_name} ({count} entries)")
            return count
        else:
            count = len(self._cache)
            self._cache.clear()
            print(f"🗑️ [Cache Cleared] All ({count} entries)")
            return count

    def get_stats(self) -> Dict:
        """
        获取缓存统计信息（供 Profiler 和 Baseline 使用）
        
        Returns:
            Dict: 缓存统计数据
              - total_entries: 总条目数
              - commands_cached: 已缓存的命令列表
              - memory_usage_mb: 估算内存占用
              - total_hits: 缓存命中次数
              - total_misses: 缓存未命中次数
              - total_requests: 总请求次数
              - hit_ratio: 命中率（百分比）
        """
        total_size = sum(len(str(v)) for v in self._cache.values())
        
        total = self._stats['total_requests']
        hits = self._stats['total_hits']
        hit_ratio = round(hits / total * 100, 2) if total > 0 else 0
        
        return {
            'total_entries': len(self._cache),
            'commands_cached': list(set(
                v['command_name'] for v in self._cache.values()
            )),
            'memory_usage_bytes': total_size,
            'memory_usage_kb': round(total_size / 1024, 2),
            'max_entries': self.max_entries,
            'utilization_percent': round(len(self._cache) / self.max_entries * 100, 2) if self.max_entries > 0 else 0,
            # Week 21 Day 5 新增: 缓存命中率统计
            'total_hits': hits,
            'total_misses': self._stats['total_misses'],
            'total_requests': total,
            'hit_ratio': hit_ratio,
        }

    def is_cacheable(self, command_name: str) -> bool:
        """检查命令是否可缓存"""
        cmd_config = self._get_command_config(command_name)
        return self.enabled and cmd_config['enabled']
