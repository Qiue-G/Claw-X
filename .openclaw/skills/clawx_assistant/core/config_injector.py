#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX Core - OpenClaw Config 注入接口（Week 22 Day 4）

提供：
- 从 OpenClaw 宿主注入配置
- 配置优先级：宿主注入 > 本地 YAML > 默认值
- 支持 cache/permission 等配置动态覆盖
"""

import os
import json
from typing import Dict, Any, Optional, List
from pathlib import Path


class OpenClawConfigInjector:
    """
    OpenClaw 配置注入器
    
    特性：
    - 从环境变量读取宿主注入的配置
    - 从 stdin 读取 JSON 配置（宿主传递）
    - 配置优先级：宿主注入 > 本地 YAML > 默认值
    - 支持热更新（重新读取配置）
    """
    
    # 默认配置
    DEFAULT_CONFIG = {
        'cache': {
            'enabled': True,
            'default_ttl_seconds': 300,
            'max_size': 1000,
            'whitelist': [],
            'blacklist': []
        },
        'permission': {
            'auto_confirm': [],
            'require_confirmation': [],
            'blocked': []
        },
        'logging': {
            'level': 'INFO',
            'format': 'jsonl',
            'output': 'file'
        },
        'observability': {
            'enabled': True,
            'metrics_enabled': True,
            'trace_enabled': True
        }
    }
    
    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = config_dir
        self._config: Optional[Dict[str, Any]] = None
        self._injected_config: Optional[Dict[str, Any]] = None
    
    def _load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        config = {}
        
        # OpenClaw 宿主注入的主配置
        injected_json = os.environ.get('OPENCLAW_CONFIG')
        if injected_json:
            try:
                config = json.loads(injected_json)
                self._injected_config = config
            except json.JSONDecodeError as e:
                # 记录错误但继续
                print(f"Warning: Failed to parse OPENCLAW_CONFIG: {e}")
        
        # 单独的缓存配置
        cache_json = os.environ.get('CLAWX_CACHE_CONFIG')
        if cache_json:
            try:
                config['cache'] = json.loads(cache_json)
            except json.JSONDecodeError:
                pass
        
        # 单独的权限配置
        perm_json = os.environ.get('CLAWX_PERMISSION_CONFIG')
        if perm_json:
            try:
                config['permission'] = json.loads(perm_json)
            except json.JSONDecodeError:
                pass
        
        return config
    
    def _load_from_stdin(self) -> Dict[str, Any]:
        """从 stdin 读取配置（宿主直接传递）"""
        import sys
        
        # 检查是否有配置数据
        if not sys.stdin.isatty():
            try:
                # 尝试读取一行 JSON
                line = sys.stdin.readline()
                if line.strip().startswith('{'):
                    config = json.loads(line)
                    if 'config' in config or 'injected_config' in config:
                        return config.get('config', config.get('injected_config', {}))
            except (json.JSONDecodeError, Exception):
                # 读取失败不影响继续
                pass
        
        return {}
    
    def _load_from_file(self) -> Dict[str, Any]:
        """从本地 YAML/JSON 文件加载配置"""
        if not self.config_dir:
            return {}
        
        config = {}
        config_path = Path(self.config_dir)
        
        # 尝试加载 config.yaml
        yaml_file = config_path / 'config.yaml'
        if yaml_file.exists():
            try:
                import yaml
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f) or {}
            except ImportError:
                # yaml 模块未安装
                pass
            except Exception:
                pass
        
        # 尝试加载 config.json
        json_file = config_path / 'config.json'
        if json_file.exists() and not config:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            except Exception:
                pass
        
        return config
    
    def _merge_configs(self, *configs: Dict[str, Any]) -> Dict[str, Any]:
        """合并多个配置（后者优先级高）"""
        import copy
        
        result = copy.deepcopy(self.DEFAULT_CONFIG)
        
        for config in configs:
            if not config:
                continue
            
            for key, value in config.items():
                if isinstance(value, dict) and key in result and isinstance(result[key], dict):
                    # 递归合并字典
                    result[key].update(value)
                else:
                    # 直接覆盖
                    result[key] = value
        
        return result
    
    def get_config(self, force_reload: bool = False) -> Dict[str, Any]:
        """
        获取合并后的配置
        
        优先级：
        1. 环境变量注入（OPENCLAW_CONFIG 等）
        2. stdin 注入
        3. 本地文件（config.yaml / config.json）
        4. 默认配置
        
        Args:
            force_reload: 是否强制重新加载
        
        Returns:
            合并后的配置字典
        """
        if self._config is not None and not force_reload:
            return self._config
        
        # 从各个来源加载配置
        env_config = self._load_from_env()
        stdin_config = self._load_from_stdin()
        file_config = self._load_from_file()
        
        # 合并配置（优先级从低到高）
        self._config = self._merge_configs(
            file_config,      # 本地文件
            stdin_config,     # stdin 注入
            env_config        # 环境变量（最高优先级）
        )
        
        return self._config
    
    def get_cache_config(self) -> Dict[str, Any]:
        """获取缓存配置"""
        config = self.get_config()
        return config.get('cache', self.DEFAULT_CONFIG['cache'])
    
    def get_permission_config(self) -> Dict[str, Any]:
        """获取权限配置"""
        config = self.get_config()
        return config.get('permission', self.DEFAULT_CONFIG['permission'])
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        config = self.get_config()
        return config.get('logging', self.DEFAULT_CONFIG['logging'])
    
    def get_observability_config(self) -> Dict[str, Any]:
        """获取可观测性配置"""
        config = self.get_config()
        return config.get('observability', self.DEFAULT_CONFIG['observability'])
    
    def is_cache_enabled(self) -> bool:
        """检查缓存是否启用"""
        config = self.get_cache_config()
        return config.get('enabled', True)
    
    def get_cache_ttl(self) -> int:
        """获取默认缓存 TTL（秒）"""
        config = self.get_cache_config()
        return config.get('default_ttl_seconds', 300)
    
    def get_cache_whitelist(self) -> List[str]:
        """获取缓存白名单"""
        config = self.get_cache_config()
        return config.get('whitelist', [])
    
    def get_cache_blacklist(self) -> List[str]:
        """获取缓存黑名单"""
        config = self.get_cache_config()
        return config.get('blacklist', [])
    
    def requires_confirmation(self, command: str) -> bool:
        """检查命令是否需要确认"""
        config = self.get_permission_config()
        require_list = config.get('require_confirmation', [])
        return command in require_list
    
    def is_auto_confirm(self, command: str) -> bool:
        """检查命令是否自动确认"""
        config = self.get_permission_config()
        auto_list = config.get('auto_confirm', [])
        return command in auto_list
    
    def is_blocked(self, command: str) -> bool:
        """检查命令是否被阻止"""
        config = self.get_permission_config()
        blocked_list = config.get('blocked', [])
        return command in blocked_list
    
    def reload(self):
        """重新加载配置"""
        self._config = None
        self.get_config()
    
    def export_config(self) -> str:
        """导出当前配置为 JSON 字符串"""
        return json.dumps(self.get_config(), indent=2, ensure_ascii=False)


# 全局单例
_global_injector: Optional[OpenClawConfigInjector] = None


def get_config_injector(config_dir: Optional[str] = None) -> OpenClawConfigInjector:
    """获取全局配置注入器实例"""
    global _global_injector
    if _global_injector is None:
        _global_injector = OpenClawConfigInjector(config_dir=config_dir)
    return _global_injector


def get_config() -> Dict[str, Any]:
    """便捷函数：获取配置"""
    return get_config_injector().get_config()


def get_cache_config() -> Dict[str, Any]:
    """便捷函数：获取缓存配置"""
    return get_config_injector().get_cache_config()


def get_permission_config() -> Dict[str, Any]:
    """便捷函数：获取权限配置"""
    return get_config_injector().get_permission_config()


# 示例：宿主如何使用
if __name__ == '__main__':
    # 示例 1：通过环境变量注入
    # export OPENCLAW_CONFIG='{"cache":{"enabled":true,"ttl":600},"permission":{"auto_confirm":["git status"]}}'
    
    # 示例 2：通过 stdin 注入
    # echo '{"config":{"cache":{"enabled":false}}}' | python config_injector.py
    
    injector = get_config_injector()
    
    print("=== 当前配置 ===")
    print(injector.export_config())
    
    print("\n=== 缓存配置 ===")
    print(f"启用：{injector.is_cache_enabled()}")
    print(f"TTL: {injector.get_cache_ttl()}s")
    print(f"白名单：{injector.get_cache_whitelist()}")
    
    print("\n=== 权限配置 ===")
    print(f"自动确认：{injector.get_permission_config().get('auto_confirm', [])}")
    print(f"需要确认：{injector.get_permission_config().get('require_confirmation', [])}")
