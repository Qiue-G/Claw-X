# -*- coding: utf-8 -*-
"""
ClawX Core - L4: Context Management
Manages session state, conversation history, token counting, and context window optimization.
"""

import os
import time
import json
import re
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

try:
    import tiktoken
    HAS_TIKTOKEN = True
except ImportError:
    HAS_TIKTOKEN = False

class ContextCompressor:
    """Intelligent context compressor for session history."""
    def __init__(self, max_tokens=4000, compression_ratio=0.3):
        self.max_tokens = max_tokens
        self.compression_ratio = compression_ratio
    
    def compress_history(self, history: List[Dict], current_query: str) -> List[Dict]:
        """Compress history while retaining key information."""
        if len(history) < 10:
            return history
        
        # Keep recent 10 messages
        recent = history[-10:]
        
        # Summarize older messages if there are many
        if len(history) > 20:
            early_summary = self._summarize_messages(history[:-20])
            return [early_summary] + recent
        
        return history
    
    def _summarize_messages(self, messages: List[Dict]) -> Dict:
        """Generate a summary of messages."""
        topics = self._extract_topics(messages)
        key_results = self._extract_results(messages)
        
        return {
            'role': 'system',
            'type': 'summary',
            'content': f"Summary of previous conversation: Topics: {', '.join(topics)}. Key Results: {'; '.join(key_results)}",
            'metadata': {
                'topics': topics,
                'key_results': key_results,
                'original_count': len(messages)
            }
        }
    
    def _extract_topics(self, messages: List[Dict]) -> List[str]:
        topics = []
        for m in messages:
            content = m.get('content', '').lower()
            if any(k in content for k in ['code', '代码', 'bug', 'error']): topics.append('Debug/Code')
            if any(k in content for k in ['design', '设计', 'ui', 'ux']): topics.append('Design')
            if any(k in content for k in ['perf', '性能', 'optimize']): topics.append('Performance')
        return list(set(topics))
    
    def _extract_results(self, messages: List[Dict]) -> List[str]:
        results = []
        for m in messages:
            content = m.get('content', '')
            if any(k in content for k in ['success', '成功', 'done', '完成']):
                results.append(content[:50] + "...")
        return results

class TokenManager:
    """Precise token counting and context window management."""
    def __init__(self, model_context_size: int = 128000):
        self.model_context_size = model_context_size
        self.encoder = None
        if HAS_TIKTOKEN:
            try:
                self.encoder = tiktoken.get_encoding("cl100k_base")
            except:
                pass

    def count_tokens(self, text: str) -> int:
        if not text: return 0
        if self.encoder:
            try: return len(self.encoder.encode(text))
            except: pass
        return len(text) // 3 + 1

    def count_messages_tokens(self, messages: List[Dict]) -> int:
        total = 0
        for msg in messages:
            content = msg.get('content', '')
            total += self.count_tokens(content) + 4 # Overhead
        return total

    def fit_to_context(self, messages: List[Dict], max_tokens: int = None, reserved: int = 2000) -> List[Dict]:
        limit = max_tokens or self.model_context_size
        target = limit - reserved
        
        current = self.count_messages_tokens(messages)
        if current <= target:
            return messages
            
        # Keep system message and recent messages
        system_msg = messages[0] if messages and messages[0].get('role') == 'system' else None
        other_msgs = messages[1:] if system_msg else messages
        
        selected = []
        curr_tokens = self.count_messages_tokens([system_msg]) if system_msg else 0
        
        for msg in reversed(other_msgs):
            tokens = self.count_messages_tokens([msg])
            if curr_tokens + tokens <= target:
                selected.insert(0, msg)
                curr_tokens += tokens
            else:
                break
        
        if system_msg:
            selected.insert(0, system_msg)
        return selected

class Session:
    """Represents a single conversation session."""
    def __init__(self, session_id: str):
        self.id = session_id
        self.history: List[Dict] = []
        self.metadata: Dict[str, Any] = {
            'start_time': time.time(),
            'last_activity': time.time(),
            'evolution_points': 0,
            'tool_usage': {},
            'command_usage': {}
        }

    def add_message(self, role: str, content: str, **kwargs):
        msg = {'role': role, 'content': content, 'timestamp': datetime.now().isoformat()}
        msg.update(kwargs)
        self.history.append(msg)
        self.metadata['last_activity'] = time.time()
        self.metadata['evolution_points'] += 1

    def to_dict(self) -> Dict:
        return {'id': self.id, 'history': self.history, 'metadata': self.metadata}

    @classmethod
    def from_dict(cls, data: Dict) -> 'Session':
        s = cls(data['id'])
        s.history = data.get('history', [])
        s.metadata = data.get('metadata', {})
        return s

class ContextManager:
    """Unified L4 Context Orchestrator."""
    def __init__(self, storage_path: str = None):
        self.sessions: Dict[str, Session] = {}
        self.compressor = ContextCompressor()
        self.token_manager = TokenManager()
        # Change to project-local path to avoid permission issues
        self.storage_path = storage_path or os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'sessions.json')
        self._load_sessions()

    def _load_sessions(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for sid, sdata in data.items():
                        self.sessions[sid] = Session.from_dict(sdata)
            except Exception:
                pass

    def save_sessions(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                data = {sid: s.to_dict() for sid, s in self.sessions.items()}
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def get_session(self, session_id: str) -> Session:
        if session_id not in self.sessions:
            self.sessions[session_id] = Session(session_id)
        return self.sessions[session_id]

    def get_optimized_context(self, session_id: str, current_query: str = None) -> List[Dict]:
        session = self.get_session(session_id)
        # 1. Compress if too long
        compressed = self.compressor.compress_history(session.history, current_query or "")
        # 2. Fit to token window
        final = self.token_manager.fit_to_context(compressed)
        return final

    def update_usage(self, session_id: str, tool_name: str = None, command_name: str = None):
        session = self.get_session(session_id)
        if tool_name:
            session.metadata['tool_usage'][tool_name] = session.metadata['tool_usage'].get(tool_name, 0) + 1
        if command_name:
            session.metadata['command_usage'][command_name] = session.metadata['command_usage'].get(command_name, 0) + 1
