"""
Week 10: 配置管理器

负责加载、验证、热重载系统配置。
配置源优先级：环境变量 > 配置文件 > 默认值
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import threading


class ConfigManager:
    """配置管理器（单例）"""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True

        self._config: Dict[str, Any] = {}
        self._watchers = []
        self._config_path = self._find_config_path()
        self._last_modified = 0
        self._load_config()

    def _find_config_path(self) -> Path:
        """定位配置文件路径"""
        # 优先使用临时目录避免只读文件系统问题
        temp_config = Path(f'/tmp/clawx-config-{os.environ.get("USER", "unknown")}/config.yaml')
        
        candidates = [
            Path('.openclaw/config.yaml'),
            temp_config,
            Path('~/.config/clawx/config.yaml').expanduser(),
            Path('/etc/clawx/config.yaml'),
        ]
        for p in candidates:
            if p.exists():
                return p
        
        # 如果都不存在，创建临时配置
        return temp_config
        return Path('.openclaw/config.yaml')  # 默认位置（可能不存在）

    def _load_config(self):
        """加载配置文件（如果存在）"""
        # 使用临时目录避免只读文件系统问题
        user = os.environ.get('USER', 'unknown')
        defaults = {
            'features': {
                'enable_mcp': True,
                'enable_memory_enhancer': True,
                'enable_audit': True,
                'enable_observability': True,
            },
            'logging': {
                'level': 'INFO',
                'format': 'json',
                'output': 'both',
                'file_path': f'/tmp/clawx-logs-{user}/clawx.log',
            },
            'audit': {
                'enabled': True,
                'log_sensitive_operations': True,
                'retention_days': 90,
                'storage_path': f'/tmp/clawx-audit-{user}/audit',
            },
            'performance': {
                'slow_command_threshold_ms': 5000,
                'alert_on_slow_commands': False,
            },
            'routing': {
                'default_agent': 'main',
                'confidence_threshold': 0.6,
            }
        }

        if self._config_path.exists():
            try:
                with open(self._config_path, 'r') as f:
                    file_config = yaml.safe_load(f) or {}
                self._config = self._merge_dict(defaults, file_config)
            except Exception as e:
                print(f"[ConfigManager] 加载配置失败 ({self._config_path}): {e}")
                self._config = defaults
        else:
            self._config = defaults

        # 环境变量覆盖（CONFIG_前缀，JSON 格式）
        for key in os.environ:
            if key.startswith('CONFIG_'):
                path = key[7:].lower().split('__')
                value = os.environ[key]
                try:
                    value = json.loads(value)
                except:
                    pass
                self._set_nested(self._config, path, value)

        self._last_modified = self._config_path.stat().st_mtime if self._config_path.exists() else 0

    def _merge_dict(self, base: Dict, overlay: Dict) -> Dict:
        """递归合并字典（overlay 覆盖 base）"""
        result = base.copy()
        for k, v in overlay.items():
            if k in result and isinstance(result[k], dict) and isinstance(v, dict):
                result[k] = self._merge_dict(result[k], v)
            else:
                result[k] = v
        return result

    def _set_nested(self, config: Dict, path: list, value):
        """设置嵌套路径的值"""
        cur = config
        for p in path[:-1]:
            if p not in cur:
                cur[p] = {}
            cur = cur[p]
        cur[path[-1]] = value

    def get(self, *keys, default=None):
        """获取配置项，例如 get('logging', 'level')"""
        cur = self._config
        for k in keys:
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                return default
        return cur

    def reload_if_modified(self) -> bool:
        """检查并热重载配置文件"""
        if not self._config_path.exists():
            return False
        mtime = self._config_path.stat().st_mtime
        if mtime > self._last_modified:
            self._load_config()
            for cb in self._watchers:
                try:
                    cb(self._config)
                except Exception as e:
                    print(f"[ConfigManager] watcher 异常: {e}")
            return True
        return False

    def register_watcher(self, callback):
        """注册配置变更回调"""
        self._watchers.append(callback)

    def as_dict(self) -> Dict[str, Any]:
        """返回完整配置副本"""
        return self._config.copy()


# 全局访问点
config = ConfigManager()
