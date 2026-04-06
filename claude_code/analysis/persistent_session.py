# -*- coding: utf-8 -*-
"""
Week 2 核心模块 1: PersistentSessionManager
持久化会话管理器 - 支持跨会话保存、恢复、导出
"""

import json
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import threading
import uuid

class PersistentSessionManager:
    """持久化会话管理器"""

    def __init__(self, storage_path='./data/sessions'):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.sessions = {}  # 内存缓存
        self.active_session_id = None
        self._lock = threading.RLock()  # 可重入锁，支持递归
        self._load_all_sessions()

    def _load_all_sessions(self):
        """从磁盘加载所有会话"""
        for file in self.storage_path.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    session = json.load(f)
                    self.sessions[session['id']] = session
            except Exception as e:
                print(f"⚠️ 加载会话失败 {file}: {e}")

    def create_session(self, user_id=None, metadata=None, agent_type=None) -> str:
        """创建新会话

        Args:
            user_id: 用户标识(可选)
            metadata: 元数据(可选)
            agent_type: Agent 类型 ('SuXiao' 或 'Yunisi')

        Returns:
            session_id: 新会话 ID
        """
        session_id = f"session_{int(time.time())}_{uuid4()[:8]}"
        session = {
            'id': session_id,
            'user_id': user_id,
            'agent_type': agent_type,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'start_time': time.time(),  # 会话开始时间(用于计算耗时)
            'metadata': metadata or {},
            'messages': [],
            'context': {},
            'memory_snapshot': {'short_term': [], 'working': {}, 'long_term': {}},
            'tools_used': [],
            'evolution_snapshot': None,
            'status': 'active'
        }
        self.sessions[session_id] = session
        self.active_session_id = session_id
        self._save_to_disk(session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict]:
        """获取会话(优先内存,其次磁盘)"""
        if session_id in self.sessions:
            return self.sessions[session_id]

        session_file = self.storage_path / f"{session_id}.json"
        if session_file.exists():
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session = json.load(f)
                    self.sessions[session_id] = session  # 缓存
                    return session
            except Exception as e:
                print(f"❌ 加载会话失败 {session_id}: {e}")

        return None

    def get_active_session(self) -> Optional[Dict]:
        """获取当前活动会话"""
        if self.active_session_id:
            return self.get_session(self.active_session_id)
        return None

    def get_or_create_session(self, user_id=None, agent_type=None) -> Dict:
        """获取或创建会话(返回会话对象)

        如果存在活动会话则返回该会话对象,否则创建新会话。
        """
        if self.active_session_id:
            session = self.get_session(self.active_session_id)
            if session:
                return session
        # 创建新会话
        session_id = self.create_session(user_id=user_id, agent_type=agent_type)
        return self.get_session(session_id) or {'id': session_id}

    def set_active_session(self, session_id: str) -> bool:
        """设置活动会话"""
        session = self.get_session(session_id)
        if session:
            self.active_session_id = session_id
            return True
        return False

    def update_session(self, session_id: str, data: Dict):
        """更新会话数据(键值对)"""
        session = self.get_session(session_id)
        if session:
            # 更新顶层字段
            for key, value in data.items():
                session[key] = value
            session['updated_at'] = datetime.now().isoformat()
            self._save_to_disk(session_id)
            return True
        return False

    def add_message(self, role: str, content: str, metadata: Dict = None) -> bool:
        """添加消息到当前活动会话

        Args:
            role: 消息角色 ('user', 'assistant', 'system', 'tool')
            content: 消息内容
            metadata: 附加元数据

        Returns:
            bool: 是否成功
        """
        session = self.get_active_session()
        if not session:
            return False

        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'metadata': metadata or {}
        }

        session['messages'].append(message)
        session['updated_at'] = datetime.now().isoformat()
        self._save_to_disk(session['id'])
        return True

    def get_messages(self, session_id: str = None, limit: int = None,
                     reverse: bool = False) -> List[Dict]:
        """获取会话消息

        Args:
            session_id: 会话ID(None=当前活动会话)
            limit: 限制数量
            reverse: 是否逆序(默认时间正序)

        Returns:
            消息列表
        """
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if not session:
            return []

        messages = session['messages']
        if not reverse:
            messages = messages[::-1] if limit else messages

        if limit:
            return messages[:limit]
        return messages

    def update_context(self, key: str, value: Any, session_id: str = None):
        """更新会话上下文

        Args:
            key: 上下文键
            value: 上下文值
            session_id: 会话ID(None=当前活动会话)
        """
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if session:
            session['context'][key] = value
            session['updated_at'] = datetime.now().isoformat()
            self._save_to_disk(session['id'])

    def get_context(self, key: str = None, session_id: str = None, default=None):
        """获取会话上下文"""
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if not session:
            return default

        if key is None:
            return session['context']
        return session['context'].get(key, default)

    def record_tool_usage(self, tool_name: str, execution_time: float = None,
                          success: bool = True, session_id: str = None):
        """记录工具使用"""
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if session:
            tool_record = {
                'tool': tool_name,
                'timestamp': datetime.now().isoformat(),
                'execution_time': execution_time,
                'success': success
            }
            session['tools_used'].append(tool_record)
            session['updated_at'] = datetime.now().isoformat()
            self._save_to_disk(session['id'])

    def snapshot_memory(self, memory_system, session_id: str = None):
        """记忆快照(保存当前记忆状态)"""
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if session and memory_system:
            try:
                snapshot = {
                    'short_term': getattr(memory_system, 'short_term', {}).get('memory', []),
                    'working': getattr(memory_system, 'working', {}).memory,
                    'long_term': getattr(memory_system, 'long_term', {}).get('_storage', {})
                }
                session['memory_snapshot'] = snapshot
                session['updated_at'] = datetime.now().isoformat()
                self._save_to_disk(session['id'])
            except Exception as e:
                print(f"⚠️ 记忆快照失败: {e}")

    def snapshot_evolution(self, evolution_system, session_id: str = None):
        """进化状态快照"""
        session = self.get_session(session_id) if session_id else self.get_active_session()
        if session and evolution_system:
            try:
                snapshot = {
                    'level': evolution_system.level,
                    'exp': evolution_system.exp,
                    'achievements': evolution_system.achievements
                }
                session['evolution_snapshot'] = snapshot
                session['updated_at'] = datetime.now().isoformat()
                self._save_to_disk(session['id'])
            except Exception as e:
                print(f"⚠️ 进化快照失败: {e}")

    def list_sessions(self, user_id: str = None, limit: int = 20) -> List[Dict]:
        """列出所有会话

        Args:
            user_id: 过滤用户ID(None=所有)
            limit: 最大返回数

        Returns:
            会话摘要列表
        """
        sessions = []
        for session in self.sessions.values():
            if user_id and session.get('user_id') != user_id:
                continue
            sessions.append({
                'id': session['id'],
                'created_at': session['created_at'],
                'updated_at': session['updated_at'],
                'agent_type': session.get('agent_type'),
                'message_count': len(session['messages']),
                'user_id': session.get('user_id'),
                'status': session.get('status')
            })

        # 按更新时间倒序
        sessions.sort(key=lambda x: x['updated_at'], reverse=True)
        return sessions[:limit]

    def export_session(self, session_id: str, format: str = 'json') -> Optional[str]:
        """导出会话

        Args:
            session_id: 会话ID
            format: 导出格式 ('json' 或 'text')

        Returns:
            导出的字符串内容
        """
        session = self.get_session(session_id)
        if not session:
            return None

        if format == 'json':
            return json.dumps(session, ensure_ascii=False, indent=2)
        elif format == 'text':
            return self._format_as_text(session)
        else:
            return session

    def _format_as_text(self, session: Dict) -> str:
        """格式化为可读文本"""
        lines = [
            f"会话 ID: {session['id']}",
            f"Agent: {session.get('agent_type', 'Unknown')}",
            f"创建时间: {session['created_at']}",
            f"更新时间: {session['updated_at']}",
            f"消息数: {len(session['messages'])}",
            f"用户: {session.get('user_id', 'N/A')}",
            "",
            "=== 消息历史 ==="
        ]

        for i, msg in enumerate(session['messages'], 1):
            role = msg.get('role', 'unknown')
            timestamp = msg.get('timestamp', '')
            content = msg.get('content', '')[:200]  # 限制长度
            if len(msg.get('content', '')) > 200:
                content += "..."
            lines.append(f"\n[{i}] {role.upper()} ({timestamp})")
            lines.append(f"{content}")

            # 显示工具使用记录
            if msg.get('metadata', {}).get('tools_used'):
                tools = msg['metadata']['tools_used']
                lines.append(f"  工具: {', '.join(tools)}")

        # 上下文摘要
        if session.get('context'):
            lines.extend([
                "",
                "=== 上下文 ===",
                json.dumps(session['context'], ensure_ascii=False, indent=2)
            ])

        # 工具使用统计
        if session.get('tools_used'):
            lines.extend([
                "",
                "=== 工具统计 ==="
            ])
            tool_counts = {}
            for tool_rec in session['tools_used']:
                tool = tool_rec['tool']
                tool_counts[tool] = tool_counts.get(tool, 0) + 1
            for tool, count in sorted(tool_counts.items(), key=lambda x: x[1], reverse=True):
                lines.append(f"  {tool}: {count} 次")

        return "\n".join(lines)

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        with self._lock:
            if session_id in self.sessions:
                del self.sessions[session_id]

            session_file = self.storage_path / f"{session_id}.json"
            if session_file.exists():
                try:
                    session_file.unlink()
                    return True
                except:
                    return False
            return True

    def delete_sessions(self, session_ids: List[str]) -> int:
        """批量删除会话
        
        Args:
            session_ids: 会话 ID 列表
            
        Returns:
            成功删除的数量（幂等：已不存在的会话不计数）
        """
        if not session_ids:
            return 0
        
        with self._lock:
            deleted_count = 0
            for session_id in session_ids:
                existed = False
                
                # 从内存删除
                if session_id in self.sessions:
                    del self.sessions[session_id]
                    existed = True
                
                # 从磁盘删除
                session_file = self.storage_path / f"{session_id}.json"
                if session_file.exists():
                    try:
                        session_file.unlink()
                        existed = True
                    except:
                        pass
                
                if existed:
                    deleted_count += 1
            
            # 如果删除的是当前活动会话，清除活动状态
            if self.active_session_id in session_ids:
                self.active_session_id = None
            
            return deleted_count

    def _save_to_disk(self, session_id: str):
        """保存会话到磁盘"""
        session = self.sessions.get(session_id)
        if session:
            try:
                file_path = self.storage_path / f"{session_id}.json"
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(session, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"❌ 保存会话失败 {session_id}: {e}")

    def save_all_sessions(self):
        """保存所有会话到磁盘"""
        for session_id in self.sessions:
            self._save_to_disk(session_id)

    def cleanup_old_sessions(self, days: int = 30):
        """清理旧会话(软删除,标记为非活跃)"""
        from datetime import timedelta
        cutoff_date = datetime.now() - timedelta(days=days)

        cleaned = 0
        for session in list(self.sessions.values()):
            updated_str = session.get('updated_at', session.get('created_at'))
            try:
                updated = datetime.fromisoformat(updated_str.replace('Z', '+00:00'))
            except:
                continue

            if updated < cutoff_date:
                session['status'] = 'archived'
                self._save_to_disk(session['id'])
                cleaned += 1

        return cleaned

    def get_stats(self) -> Dict:
        """获取会话统计"""
        total_sessions = len(self.sessions)
        active_sessions = sum(1 for s in self.sessions.values() if s.get('status') == 'active')
        total_messages = sum(len(s.get('messages', [])) for s in self.sessions.values())
        
        # 按 Agent 类型统计
        agent_counts = {}
        for s in self.sessions.values():
            agent = s.get('agent_type', 'unknown')
            agent_counts[agent] = agent_counts.get(agent, 0) + 1
        
        return {
            'total_sessions': total_sessions,
            'active_sessions': active_sessions,
            'total_messages': total_messages,
            'agent_distribution': agent_counts,
            'storage_path': str(self.storage_path)
        }
    
    def enhanced_export(self, session_id: str, format: str = 'json'):
        """增强导出（支持多种格式）
        
        Args:
            session_id: 会话ID
            format: 导出格式 ('json', 'markdown', 'html', 'pdf')
        
        Returns:
            导出的字符串内容（或 bytes 对于 PDF）
        """
        session = self.get_session(session_id)
        if not session:
            return None
        
        try:
            from week3_enhancements import SessionExporter
            exporter = SessionExporter()
            
            if format == 'json':
                return exporter.to_json(session)
            elif format == 'markdown':
                return exporter.to_markdown(session)
            elif format == 'html':
                return exporter.to_html(session)
            elif format == 'pdf':
                return exporter.to_pdf(session)
            else:
                return self.export_session(session_id, format='json')  # 回退
        except ImportError:
            # 回退到基础 JSON 导出
            return self.export_session(session_id, format='json')
    
    def get_session_stats(self, session_id: str) -> Dict:
        """获取单个会话的统计信息（兼容旧接口）"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        # 计算统计
        total_queries = len(session.get('messages', []))
        
        # 进化点数（从 snapshot 或旧字段）
        evolution_points = 0
        if 'evolution_snapshot' in session and session['evolution_snapshot']:
            evolution_points = session['evolution_snapshot'].get('exp', 0)
        elif 'evolution_points' in session:
            evolution_points = session['evolution_points']
        
        # 工具使用统计（从 tools_used 字段或消息元数据）
        tool_usage = {}
        
        # 方式1: 从 session 根工具的 tools_used 字段（如果是列表）
        if 'tools_used' in session:
            tools_list = session['tools_used']
            if isinstance(tools_list, list):
                for tool_rec in tools_list:
                    if isinstance(tool_rec, dict):
                        tool = tool_rec.get('tool', 'unknown')
                    else:
                        tool = str(tool_rec)
                    tool_usage[tool] = tool_usage.get(tool, 0) + 1
        
        # 方式2: 从消息中提取（更准确）
        for msg in session.get('messages', []):
            msg_tools = msg.get('metadata', {}).get('tools_used', [])
            if isinstance(msg_tools, list):
                for tool in msg_tools:
                    tool_usage[tool] = tool_usage.get(tool, 0) + 1
        
        # 命令使用统计（可能不存在）
        command_usage = session.get('command_usage', {})
        
        return {
            'total_queries': total_queries,
            'evolution_points': evolution_points,
            'tool_usage': tool_usage,
            'command_usage': command_usage
        }
    
    def get_evolution_level(self, session_or_points):
        """获取或计算进化等级（兼容旧接口）
        
        可以接收 session_id 或直接的 evolution_points
        """
        if isinstance(session_or_points, (int, float)):
            points = int(session_or_points)
        else:
            # 获取会话的进化点数
            session = self.get_session(session_or_points)
            if not session:
                return 1
            if 'evolution_snapshot' in session and session['evolution_snapshot']:
                points = session['evolution_snapshot'].get('exp', 0)
            elif 'evolution_points' in session:
                points = session['evolution_points']
            else:
                points = 0
        
        # 计算等级
        if points < 10:
            return 1
        elif points < 50:
            return 2
        elif points < 100:
            return 3
        elif points < 500:
            return 4
        else:
            return 5


# 辅助函数
def uuid4():
    """生成 UUID v4"""
    import random
    return f"{random.randint(0, 0xffffffff):08x}-{random.randint(0, 0xffff):04x}-{random.randint(0, 0xffff):04x}-{random.randint(0, 0xffff):04x}-{random.randint(0, 0xffffffff):08x}"
