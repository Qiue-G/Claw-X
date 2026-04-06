"""
Week 10: 可观测性模块

提供结构化日志、性能指标、链路追踪。
"""

import json
import os
import sys
import time
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from contextlib import contextmanager
from enum import Enum

from config_manager import config


class LogLevel(Enum):
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40
    CRITICAL = 50


class StructuredLogger:
    """结构化日志器（JSON 格式）"""

    def __init__(self, name: str):
        self.name = name
        self.level = LogLevel[config.get('logging', 'level', default='INFO')]
        self.output = config.get('logging', 'output', default='both')

        user = os.environ.get('USER', 'unknown')
        fallback_log_file = Path(f'/tmp/clawx-logs-{user}/clawx.log')
        configured_path = Path(
            config.get('logging', 'file_path', default=str(fallback_log_file))
        ).expanduser()

        self.log_file = configured_path
        if self.output in ('file', 'both'):
            try:
                self.log_file.parent.mkdir(parents=True, exist_ok=True)
            except (OSError, PermissionError) as e:
                self.log_file = fallback_log_file
                self.log_file.parent.mkdir(parents=True, exist_ok=True)
                print(f"⚠️  日志目录不可写，回退到临时目录：{self.log_file.parent} ({e})")

        self._lock = threading.Lock()

    def _write(self, level: LogLevel, message: str, **kwargs):
        if level.value < self.level.value:
            return

        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': level.name,
            'logger': self.name,
            'message': message,
            **kwargs
        }

        line = json.dumps(log_entry, ensure_ascii=False)

        with self._lock:
            if self.output in ('console', 'both'):
                # Compare log levels using .value to avoid Enum comparison errors
                is_warning_or_higher = level.value >= LogLevel.WARNING.value
                print(line, file=sys.stderr if is_warning_or_higher else sys.stdout)
            if self.output in ('file', 'both'):
                try:
                    with open(self.log_file, 'a', encoding='utf-8') as f:
                        f.write(line + '\n')
                except Exception as e:
                    print(f"[Logger] 文件写入失败: {e}", file=sys.stderr)

    def debug(self, msg: str, **kwargs):
        self._write(LogLevel.DEBUG, msg, **kwargs)

    def info(self, msg: str, **kwargs):
        self._write(LogLevel.INFO, msg, **kwargs)

    def warning(self, msg: str, **kwargs):
        self._write(LogLevel.WARNING, msg, **kwargs)

    def error(self, msg: str, **kwargs):
        self._write(LogLevel.ERROR, msg, **kwargs)

    def critical(self, msg: str, **kwargs):
        self._write(LogLevel.CRITICAL, msg, **kwargs)


# 全局指标收集器
class MetricsCollector:
    """简单指标收集器（计数器 + 直方图）"""

    def __init__(self):
        self._counters: Dict[str, int] = {}
        self._histograms: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

    def increment(self, name: str, value: int = 1, tags: Optional[Dict] = None):
        """计数器自增"""
        key = name
        if tags:
            key = f"{name}:{self._tags_str(tags)}"
        with self._lock:
            self._counters[key] = self._counters.get(key, 0) + value

    def timing(self, name: str, ms: float, tags: Optional[Dict] = None):
        """记录耗时（毫秒）"""
        key = name
        if tags:
            key = f"{name}:{self._tags_str(tags)}"
        with self._lock:
            self._histograms.setdefault(key, []).append(ms)

    def _tags_str(self, tags: Dict) -> str:
        return ','.join(sorted(f"{k}={v}" for k, v in tags.items()))

    def get_snapshot(self) -> Dict[str, Any]:
        """获取当前指标快照"""
        with self._lock:
            return {
                'counters': self._counters.copy(),
                'histograms': {k: {
                    'count': len(v),
                    'avg': sum(v)/len(v) if v else 0,
                    'max': max(v) if v else 0,
                    'p95': sorted(v)[int(len(v)*0.95)] if len(v) >= 20 else None
                } for k, v in self._histograms.items()}
            }


# 链路追踪
class TraceContext:
    """追踪上下文（thread-local）"""

    def __init__(self):
        self._local = threading.local()

    def start_span(self, name: str, parent_id: Optional[str] = None) -> str:
        """开始一个新 span，返回 span_id"""
        span_id = str(uuid.uuid4())[:8]
        parent = getattr(self._local, 'current_span', None)
        self._local.current_span = span_id
        self._local.span_stack = getattr(self._local, 'span_stack', []) + [span_id]
        Logger = StructuredLogger('tracing')
        Logger.debug(f"TRACE START: {name} (span={span_id}, parent={parent})")
        return span_id

    def finish_span(self, name: str, status: str = 'ok'):
        """结束当前 span"""
        stack = getattr(self._local, 'span_stack', [])
        if stack:
            span_id = stack.pop()
            if stack:
                self._local.current_span = stack[-1]
            else:
                self._local.current_span = None
            Logger = StructuredLogger('tracing')
            Logger.debug(f"TRACE END: {name} (span={span_id}, status={status})")
        else:
            Logger = StructuredLogger('tracing')
            Logger.warning(f"TRACE MISMATCH: finish without start: {name}")

    def get_current_span(self) -> Optional[str]:
        return getattr(self._local, 'current_span', None)


# 全局单例
logger = StructuredLogger('clawx')
metrics = MetricsCollector()
tracer = TraceContext()


# 装饰器：自动记录命令执行指标
def observed(command_name: str):
    """命令执行性能测量装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            start = time.time()
            try:
                result = func(*args, **kwargs)
                elapsed = (time.time() - start) * 1000
                metrics.timing('command.duration', elapsed, tags={'command': command_name})
                metrics.increment('command.success', tags={'command': command_name})
                logger.debug(f"Command {command_name} completed in {elapsed:.2f}ms")
                return result
            except Exception as e:
                elapsed = (time.time() - start) * 1000
                metrics.timing('command.duration', elapsed, tags={'command': command_name, 'status': 'error'})
                metrics.increment('command.error', tags={'command': command_name})
                logger.error(f"Command {command_name} failed after {elapsed:.2f}ms: {e}")
                raise
        return wrapper
    return decorator


@contextmanager
def trace_span(name: str):
    """上下文管理器：自动追踪 Span"""
    span_id = tracer.start_span(name)
    try:
        yield span_id
        tracer.finish_span(name, status='ok')
    except Exception as e:
        tracer.finish_span(name, status='error')
        raise
