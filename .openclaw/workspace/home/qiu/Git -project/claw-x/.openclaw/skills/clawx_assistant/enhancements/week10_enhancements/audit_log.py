"""
Week 10: 审计日志系统

记录敏感操作，支持查询和导出。
审计日志追加写入，不可篡改。
"""

import json
import os
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, List
from enum import Enum

from config_manager import config


class AuditAction(Enum):
    FILE_DELETE = 'file_delete'
    FILE_WRITE = 'file_write'
    COMMAND_EXEC = 'command_exec'
    GIT_FORCE_PUSH = 'git_force_push'
    AI_DECISION = 'ai_decision'
    CONFIG_CHANGE = 'config_change'
    LOGIN = 'login'
    LOGOUT = 'logout'


class AuditLogger:
    """审计日志器"""

    def __init__(self):
        self.enabled = config.get('audit', 'enabled', default=True)
        self.log_sensitive = config.get('audit', 'log_sensitive_operations', default=True)
        self.retention_days = config.get('audit', 'retention_days', default=90)
        
        # 使用临时目录避免只读文件系统问题
        default_path = Path(f'/tmp/clawx-audit-{os.environ.get("USER", "unknown")}/audit')
        config_path = config.get('audit', 'storage_path', default=str(default_path))
        self.storage_path = Path(config_path).expanduser()
        
        try:
            self.storage_path.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError) as e:
            # 如果无法创建目录，使用 /tmp
            self.storage_path = Path(f'/tmp/clawx-audit-{os.environ.get("USER", "unknown")}/audit')
            self.storage_path.mkdir(parents=True, exist_ok=True)
            print(f"⚠️  审计日志使用临时目录：{self.storage_path}")

        self._lock = threading.Lock()
        self._current_log = self._open_current_log()

    def _open_current_log(self):
        """打开当日审计日志文件（追加模式）"""
        date_str = datetime.utcnow().strftime('%Y-%m-%d')
        log_file = self.storage_path / f'audit-{date_str}.jsonl'
        return open(log_file, 'a', encoding='utf-8')

    def record(self, action: AuditAction, user: str, resource: str, details: Dict[str, Any], trace_id: Optional[str] = None):
        """记录一条审计日志"""
        if not self.enabled:
            return

        # 如果需要记录敏感操作，但当前是敏感操作，则一定记录
        # 否则根据策略决定（这里简化为全部记录）
        entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'action': action.value,
            'user': user,
            'resource': resource,
            'details': details,
            'trace_id': trace_id,
        }

        line = json.dumps(entry, ensure_ascii=False)

        with self._lock:
            try:
                self._current_log.write(line + '\n')
                self._current_log.flush()
            except Exception as e:
                # 审计失败不应影响主流程
                print(f"[AuditLogger] 写入失败: {e}")

        # 检查是否需要切换日志文件（新的一天）
        self._check_rollover()

    def _check_rollover(self):
        """检查是否需要切换到新文件"""
        today = datetime.utcnow().strftime('%Y-%m-%d')
        current_name = self._current_log.name
        if today not in current_name:
            self._current_log.close()
            self._current_log = self._open_current_log()

    def query(self, start_date: str, end_date: str, action: Optional[AuditAction] = None, user: Optional[str] = None) -> List[Dict]:
        """查询审计记录（按日期范围）"""
        results = []
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        delta = timedelta(days=1)

        cur = start
        while cur <= end:
            log_file = self.storage_path / f'audit-{cur.strftime("%Y-%m-%d")}.jsonl'
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            entry = json.loads(line)
                            if action and entry['action'] != action.value:
                                continue
                            if user and entry['user'] != user:
                                continue
                            results.append(entry)
                        except:
                            continue
            cur += delta

        return results

    def cleanup_old_logs(self):
        """清理超过保留期限的日志"""
        cutoff = datetime.utcnow() - timedelta(days=self.retention_days)
        for log_file in self.storage_path.glob('audit-*.jsonl'):
            try:
                # 从文件名解析日期
                date_str = log_file.stem.split('-', 1)[1]
                file_date = datetime.strptime(date_str, '%Y-%m-%d')
                if file_date < cutoff:
                    log_file.unlink(missing_ok=True)
            except Exception:
                continue


# 全局审计器
audit = AuditLogger()
