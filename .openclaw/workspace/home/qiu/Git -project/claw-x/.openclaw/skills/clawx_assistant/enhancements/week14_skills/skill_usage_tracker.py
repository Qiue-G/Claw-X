"""---
name: skill_usage_tracker
version: "1.0.0"
description: 命令使用追踪器（调用次数、耗时、成功/失败统计）
author: ClawX Team
tags: ['usage', 'tracking', 'metrics', 'monitoring']
commands: ["usage_stats"]
---"""

"""
技能使用追踪器

职责:
- 记录每个命令的调用次数、成功/失败率、平均耗时
- 提供使用统计查询接口（/usage_stats）
- 记录高频命令、慢命令、错误命令
- 支持按时间范围统计

数据存储结构:
{
  'command_name': {
    'total': 100,
    'success': 95,
    'fail': 5,
    'total_time_ms': 1234.56,
    'avg_time_ms': 12.34,
    'last_used': '2026-04-05T10:45:00+08:00',
    'history': [
      {'ts': '...', 'success': True, 'time_ms': 10, 'args': '...'},
      ...
    ]
  }
}
"""

import sys
import os
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta, timezone
from collections import defaultdict

try:
    from .skill_registry import get_skill_registry
except ImportError:
    get_skill_registry = None


# 时区设定（Asia/Shanghai）
TZ = timezone(timedelta(hours=8))


class SkillUsageTracker:
    """
    命令使用追踪器
    
    集成方式：
    1. 在 agent.command_system.execute_command 前后添加 wrapper
    2. 记录每次调用的 metadata
    3. 定期持久化到 JSON 文件（可选）
    """
    
    def __init__(self, storage_path: Optional[Path] = None):
        """
        初始化追踪器
        
        Args:
            storage_path: 持久化存储路径（默认 /tmp/clawx-usage.json）
        """
        self.storage_path = storage_path or Path(f'/tmp/clawx-usage-{os.getenv("USER", "unknown")}.json')
        self.data: Dict[str, Dict[str, Any]] = {}
        
        # 加载历史数据
        self._load()
        
        print(f"[SkillUsageTracker] 已初始化，存储路径: {self.storage_path}")
    
    def _load(self):
        """从磁盘加载使用记录"""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                print(f"[SkillUsageTracker] 已加载 {len(self.data)} 个命令的使用记录")
        except Exception as e:
            print(f"[SkillUsageTracker] 加载历史数据失败: {e}")
            self.data = {}
    
    def _save(self):
        """保存使用记录到磁盘"""
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[SkillUsageTracker] 保存失败: {e}")
    
    def record_call(self, command_name: str, success: bool, time_ms: float, 
                   metadata: Optional[Dict] = None):
        """
        记录一次命令调用
        
        Args:
            command_name: 命令名称
            success: 是否成功
            time_ms: 执行耗时（毫秒）
            metadata: 额外信息（如参数、session id）
        """
        now = datetime.now(TZ).isoformat()
        
        if command_name not in self.data:
            self.data[command_name] = {
                'total': 0,
                'success': 0,
                'fail': 0,
                'total_time_ms': 0.0,
                'avg_time_ms': 0.0,
                'last_used': now,
                'history': []
            }
        
        stats = self.data[command_name]
        stats['total'] += 1
        stats['last_used'] = now
        
        if success:
            stats['success'] += 1
        else:
            stats['fail'] += 1
        
        # 更新时间统计
        prev_total = stats['total_time_ms']
        stats['total_time_ms'] = prev_total + time_ms
        stats['avg_time_ms'] = stats['total_time_ms'] / stats['total']
        
        # 记录历史（限制最近 1000 条）
        record = {
            'ts': now,
            'success': success,
            'time_ms': time_ms,
            **(metadata or {})
        }
        stats['history'].append(record)
        if len(stats['history']) > 1000:
            stats['history'] = stats['history'][-500:]
        
        # 定期持久化（每 10 次调用保存一次）
        if stats['total'] % 10 == 0:
            self._save()
    
    def get_stats(self, command_name: Optional[str] = None, 
                  limit: int = 20, 
                  sort_by: str = 'total') -> Dict:
        """
        获取使用统计
        
        Args:
            command_name: 特定命令，None 表示所有
            limit: 返回数量限制
            sort_by: 排序字段 (total, avg_time_ms, success_rate, last_used)
            
        Returns:
            统计信息字典
        """
        if command_name:
            return self.data.get(command_name, {})
        
        # 转换列表并排序
        stats_list = []
        for name, data in self.data.items():
            success_rate = data['success'] / data['total'] if data['total'] > 0 else 0
            stats_list.append({
                'command': name,
                'total': data['total'],
                'success_rate': round(success_rate * 100, 1),
                'avg_time_ms': round(data['avg_time_ms'], 2),
                'last_used': data['last_used']
            })
        
        # 排序
        reverse = sort_by in ['total', 'avg_time_ms']
        if sort_by == 'success_rate':
            reverse = True
        stats_list.sort(key=lambda x: x[sort_by] if sort_by in x else 0, reverse=reverse)
        
        return {
            'commands': stats_list[:limit],
            'total_commands': len(stats_list),
            'generated_at': datetime.now(TZ).isoformat()
        }
    
    def get_slow_commands(self, threshold_ms: float = 1000.0, limit: int = 10) -> List[Dict]:
        """获取慢命令列表"""
        slow = []
        for name, data in self.data.items():
            if data['avg_time_ms'] >= threshold_ms and data['total'] >= 5:
                slow.append({
                    'command': name,
                    'avg_time_ms': round(data['avg_time_ms'], 2),
                    'total': data['total']
                })
        slow.sort(key=lambda x: x['avg_time_ms'], reverse=True)
        return slow[:limit]
    
    def get_error_prone_commands(self, error_rate_threshold: float = 0.2, 
                                min_calls: int = 5) -> List[Dict]:
        """获取高错误率命令列表"""
        error = []
        for name, data in self.data.items():
            if data['total'] >= min_calls:
                error_rate = data['fail'] / data['total']
                if error_rate >= error_rate_threshold:
                    error.append({
                        'command': name,
                        'fail_rate': round(error_rate * 100, 1),
                        'total': data['total'],
                        'fail': data['fail']
                    })
        error.sort(key=lambda x: x['fail_rate'], reverse=True)
        return error
    
    def reset_stats(self, command_name: Optional[str] = None):
        """重置统计"""
        if command_name:
            if command_name in self.data:
                del self.data[command_name]
                print(f"[SkillUsageTracker] 已重置命令 '{command_name}' 的统计")
        else:
            self.data.clear()
            print(f"[SkillUsageTracker] 已重置所有统计")
        self._save()
    
    def export_json(self, filepath: Path) -> bool:
        """导出统计数据到 JSON 文件"""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'generated_at': datetime.now(TZ).isoformat(),
                    'data': self.data
                }, f, indent=2, ensure_ascii=False)
            print(f"[SkillUsageTracker] 已导出到 {filepath}")
            return True
        except Exception as e:
            print(f"[SkillUsageTracker] 导出失败: {e}")
            return False
    
    def get_summary(self) -> Dict:
        """获取概要统计"""
        total_calls = sum(d['total'] for d in self.data.values())
        total_success = sum(d['success'] for d in self.data.values())
        total_fail = sum(d['fail'] for d in self.data.values())
        tracked_cmds = len(self.data)
        
        # 最常用命令
        top_commands = sorted(
            [(name, d['total']) for name, d in self.data.items()],
            key=lambda x: x[1], reverse=True
        )[:5]
        
        # 最近使用
        recent = sorted(
            [(name, d['last_used']) for name, d in self.data.items()],
            key=lambda x: x[1], reverse=True
        )[:5]
        
        return {
            'tracked_commands': tracked_cmds,
            'total_calls': total_calls,
            'success_rate': round(total_success / total_calls * 100, 1) if total_calls > 0 else 0,
            'top_commands': top_commands,
            'recent_commands': recent
        }


# 全局单例
_global_tracker: Optional[SkillUsageTracker] = None

def get_usage_tracker(storage_path: Optional[Path] = None) -> Optional[SkillUsageTracker]:
    """获取全局 Usage Tracker 实例"""
    global _global_tracker
    if _global_tracker is None:
        _global_tracker = SkillUsageTracker(storage_path)
    return _global_tracker


# 装饰器：自动追踪命令执行
def track_command(tracker: Optional[SkillUsageTracker] = None):
    """
    命令执行追踪装饰器
    
    用法:
    @track_command()
    def my_command(...):
        ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            nonlocal tracker
            if tracker is None:
                tracker = get_usage_tracker()
            
            start_time = time.perf_counter()
            success = False
            try:
                result = func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                raise
            finally:
                elapsed_ms = (time.perf_counter() - start_time) * 1000
                cmd_name = func.__name__
                # 移除 _command 后缀
                if cmd_name.endswith('_command'):
                    cmd_name = cmd_name[:-8]
                
                if tracker:
                    tracker.record_call(
                        command_name=cmd_name,
                        success=success,
                        time_ms=elapsed_ms,
                        metadata={'args_summary': str(args)[:100] if args else ''}
                    )
        return wrapper
    return decorator
