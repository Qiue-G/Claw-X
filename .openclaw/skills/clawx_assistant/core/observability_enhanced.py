#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX Core - 可观测性增强（Week 22 Day 1）

提供：
- JSONL 结构化日志输出
- Metrics snapshot 导出
- trace_id 全链路追踪增强
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict


@dataclass
class LogEntry:
    """JSONL 日志条目"""
    timestamp: str
    level: str
    trace_id: str
    event: str
    duration_ms: Optional[float] = None
    command: Optional[str] = None
    success: Optional[bool] = None
    error: Optional[str] = None
    meta: Optional[Dict[str, Any]] = None
    
    def to_json(self) -> str:
        """转换为 JSON 字符串"""
        data = {k: v for k, v in asdict(self).items() if v is not None}
        return json.dumps(data, ensure_ascii=False)


class JSONLLogger:
    """
    JSONL 结构化日志记录器
    
    特性：
    - 所有日志输出为 JSONL 格式（每行一个 JSON 对象）
    - 支持输出到文件、stdout、stderr
    - 自动关联 trace_id
    - 宿主可直接解析/展示/上传
    """
    
    def __init__(self, 
                 log_dir: Optional[str] = None,
                 log_to_stdout: bool = False,
                 log_level: str = 'INFO'):
        self.log_dir = log_dir
        self.log_to_stdout = log_to_stdout
        self.log_level = log_level.upper()
        
        # 确保日志目录存在
        if log_dir:
            Path(log_dir).mkdir(parents=True, exist_ok=True)
        
        # 当前日志文件（按天滚动）
        self.current_date = None
        self.current_file = None
    
    def _get_log_file(self) -> Optional[str]:
        """获取当前日志文件路径（按天滚动）"""
        if not self.log_dir:
            return None
        
        today = datetime.now().strftime('%Y-%m-%d')
        if self.current_date != today:
            self.current_date = today
            self.current_file = os.path.join(
                self.log_dir, 
                f'clawx_{today}.jsonl'
            )
        
        return self.current_file
    
    def _write(self, entry: LogEntry):
        """写入日志条目"""
        json_line = entry.to_json() + '\n'
        
        # 写入文件
        log_file = self._get_log_file()
        if log_file:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json_line)
        
        # 输出到 stdout/stderr
        if self.log_to_stdout:
            if entry.level in ('ERROR', 'CRITICAL'):
                print(json_line, file=sys.stderr, flush=True)
            else:
                print(json_line, file=sys.stdout, flush=True)
    
    def log(self, level: str, event: str, **kwargs):
        """记录日志"""
        # 日志级别过滤
        level_order = {'DEBUG': 0, 'INFO': 1, 'WARNING': 2, 'ERROR': 3, 'CRITICAL': 4}
        if level_order.get(level, 1) < level_order.get(self.log_level, 1):
            return
        
        entry = LogEntry(
            timestamp=datetime.now().isoformat(),
            level=level,
            event=event,
            **kwargs
        )
        
        self._write(entry)
    
    def info(self, event: str, **kwargs):
        self.log('INFO', event, **kwargs)
    
    def warning(self, event: str, **kwargs):
        self.log('WARNING', event, **kwargs)
    
    def error(self, event: str, **kwargs):
        self.log('ERROR', event, **kwargs)
    
    def debug(self, event: str, **kwargs):
        self.log('DEBUG', event, **kwargs)
    
    def command_execution(self, 
                         trace_id: str,
                         command: str,
                         duration_ms: float,
                         success: bool,
                         error: Optional[str] = None,
                         meta: Optional[Dict] = None):
        """记录命令执行日志"""
        self.info(
            event='command_execution',
            trace_id=trace_id,
            command=command,
            duration_ms=duration_ms,
            success=success,
            error=error,
            meta=meta
        )
    
    def skill_invocation(self,
                        trace_id: str,
                        skill_name: str,
                        duration_ms: float,
                        success: bool,
                        cache_hit: bool = False,
                        error: Optional[str] = None):
        """记录技能调用日志"""
        self.info(
            event='skill_invocation',
            trace_id=trace_id,
            command=skill_name,
            duration_ms=duration_ms,
            success=success,
            meta={
                'cache_hit': cache_hit,
                'error': error
            }
        )


class MetricsSnapshot:
    """
    Metrics Snapshot 导出器
    
    特性：
    - 导出内存中的指标快照
    - 支持导出到文件
    - 宿主可直接读取/展示/上传
    """
    
    def __init__(self):
        self.metrics: Dict[str, Any] = {
            'start_time': time.time(),
            'commands': {},
            'cache_stats': {
                'hits': 0,
                'misses': 0,
                'total': 0
            },
            'errors': [],
            'sessions': {}
        }
    
    def record_command(self, 
                      command: str, 
                      duration_ms: float, 
                      success: bool,
                      cache_hit: bool = False):
        """记录命令执行指标"""
        if command not in self.metrics['commands']:
            self.metrics['commands'][command] = {
                'count': 0,
                'success_count': 0,
                'error_count': 0,
                'total_duration_ms': 0,
                'cache_hits': 0
            }
        
        cmd_stats = self.metrics['commands'][command]
        cmd_stats['count'] += 1
        cmd_stats['total_duration_ms'] += duration_ms
        
        if success:
            cmd_stats['success_count'] += 1
        else:
            cmd_stats['error_count'] += 1
        
        if cache_hit:
            cmd_stats['cache_hits'] += 1
        
        # 更新缓存统计
        self.metrics['cache_stats']['total'] += 1
        if cache_hit:
            self.metrics['cache_stats']['hits'] += 1
        else:
            self.metrics['cache_stats']['misses'] += 1
    
    def record_error(self, error: str, context: Optional[Dict] = None):
        """记录错误"""
        self.metrics['errors'].append({
            'timestamp': datetime.now().isoformat(),
            'error': error,
            'context': context
        })
    
    def get_snapshot(self) -> Dict[str, Any]:
        """获取当前指标快照"""
        snapshot = self.metrics.copy()
        snapshot['captured_at'] = datetime.now().isoformat()
        snapshot['uptime_seconds'] = time.time() - snapshot['start_time']
        
        # 计算统计数据
        for cmd_name, stats in snapshot['commands'].items():
            if stats['count'] > 0:
                stats['avg_duration_ms'] = stats['total_duration_ms'] / stats['count']
                stats['success_rate'] = stats['success_count'] / stats['count']
                stats['cache_hit_rate'] = (
                    stats['cache_hits'] / stats['count'] 
                    if stats['count'] > 0 else 0
                )
        
        # 缓存命中率
        if snapshot['cache_stats']['total'] > 0:
            snapshot['cache_stats']['hit_rate'] = (
                snapshot['cache_stats']['hits'] / 
                snapshot['cache_stats']['total']
            )
        
        return snapshot
    
    def export_to_file(self, filepath: str) -> str:
        """导出到文件"""
        snapshot = self.get_snapshot()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(snapshot, f, indent=2, ensure_ascii=False)
        return filepath
    
    def export_to_stdout(self):
        """导出到 stdout"""
        snapshot = self.get_snapshot()
        print(json.dumps(snapshot, indent=2, ensure_ascii=False))


# 全局实例（可选）
_global_logger: Optional[JSONLLogger] = None
_global_metrics: Optional[MetricsSnapshot] = None


def get_logger() -> JSONLLogger:
    """获取全局日志记录器"""
    global _global_logger
    if _global_logger is None:
        # 默认配置：输出到日志目录
        log_dir = os.environ.get('CLAWX_LOG_DIR', '/tmp/clawx_logs')
        _global_logger = JSONLLogger(
            log_dir=log_dir,
            log_to_stdout=os.environ.get('CLAWX_LOG_STDOUT', 'false').lower() == 'true'
        )
    return _global_logger


def get_metrics() -> MetricsSnapshot:
    """获取全局指标收集器"""
    global _global_metrics
    if _global_metrics is None:
        _global_metrics = MetricsSnapshot()
    return _global_metrics


# 装饰器：自动记录命令执行日志
def log_command_execution(logger: Optional[JSONLLogger] = None):
    """装饰器：自动记录命令执行"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            log = logger or get_logger()
            start_time = time.time()
            trace_id = kwargs.get('context', {}).get('trace_id', 'unknown')
            command_name = func.__name__
            
            try:
                result = func(*args, **kwargs)
                duration_ms = (time.time() - start_time) * 1000
                
                # 判断成功/失败
                success = True
                error = None
                if isinstance(result, dict):
                    success = result.get('success', True)
                    error = result.get('error')
                
                log.command_execution(
                    trace_id=trace_id,
                    command=command_name,
                    duration_ms=duration_ms,
                    success=success,
                    error=error
                )
                
                # 记录指标
                get_metrics().record_command(
                    command=command_name,
                    duration_ms=duration_ms,
                    success=success
                )
                
                return result
                
            except Exception as e:
                duration_ms = (time.time() - start_time) * 1000
                log.error(
                    event='command_error',
                    trace_id=trace_id,
                    command=command_name,
                    duration_ms=duration_ms,
                    error=str(e)
                )
                get_metrics().record_error(str(e), {'command': command_name})
                raise
        
        return wrapper
    return decorator
