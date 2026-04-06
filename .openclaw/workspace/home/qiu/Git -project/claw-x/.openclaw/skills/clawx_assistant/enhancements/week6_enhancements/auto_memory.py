"""
Week 6: 自动记忆系统

采用三级存储：
- Working: 短期工作记忆（会话内）
- Short-term: 短期记忆（几天）
- Long-term: 长期记忆（永久）
- 自动提取、自动注入、自动清理
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any


class AutoMemorySystem:
    """自动记忆与上下文注入系统"""

    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.storage_path = Path(os.environ.get('OPENCLAW_DATA_DIR', '~/.openclaw')).expanduser() / 'memory'
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.working: List[Dict] = []
        self.short_term: List[Dict] = []
        self.long_term: List[Dict] = []

        self._load_memories()
        self._log(f" initialized, storage: {self.storage_path}")

    def _log(self, msg: str):
        print(f"[AutoMemory@{self.agent_name}] {msg}")

    # 记忆提取（用于消息处理）
    def extract_memories(self, text: str) -> List[Dict]:
        """
        从文本中提取有价值的记忆
        返回记忆对象列表
        """
        memories = []

        # 1. 偏好句模式 (e.g. "我喜欢/ prefers / usually")
        preference_patterns = [
            r'我(喜欢|爱|常用|习惯|倾向于|usually|prefer|like)\s+(.+?)[。.！!]',
            r'(?:建议|最好|应该)\s+(.+?)[。.！!]',
        ]
        for pat in preference_patterns:
            for m in re.finditer(pat, text, re.I):
                memories.append({
                    'type': 'preference',
                    'content': m.group(0).strip(),
                    'source': 'user_message'
                })

        # 2. 事实/约定提取
        fact_patterns = [
            r'我们(约定|规定|决定|decide|agree)\s+(.+?)[。.！!]',
            r'(?:这个项目|该服务|那个库)\s+(?:使用|基于|基于|使用|依赖)\s+(.+?)[。.！!]',
        ]
        for pat in fact_patterns:
            for m in re.finditer(pat, text, re.I):
                memories.append({
                    'type': 'fact',
                    'content': m.group(0).strip(),
                    'source': 'user_message'
                })

        # 3. 技术细节提取 (URL, repo, command, error code)
        # URLs
        for url in re.findall(r'https?://\S+', text):
            memories.append({
                'type': 'reference',
                'content': url,
                'source': 'user_message'
            })
        # Git repo
        for repo in re.findall(r'[\w\-]+/[\w\-]+', text):
            if '/' in repo and len(repo) > 3:
                memories.append({
                    'type': 'github_repo',
                    'content': repo,
                    'source': 'user_message'
                })

        # 纯命令代码块
        code_blocks = re.findall(r'```(?:bash|shell|python|js|json)?\n([\s\S]*?)```', text)
        for block in code_blocks[:3]:  # 最多 3 个
            cmd = block.strip().split('\n')[0][:80]  # 取第一行
            if cmd:
                memories.append({
                    'type': 'command',
                    'content': cmd,
                    'source': 'user_message'
                })

        # 去重
        uniq = []
        seen = set()
        for m in memories:
            key = (m['type'], m['content'][:50])
            if key not in seen:
                seen.add(key)
                uniq.append(m)

        self._log(f"extracted {len(uniq)} memories from text")
        return uniq

    # 上下文注入（到提示词）
    def inject_relevant_memories(self, query: str, max_items: int = 5) -> List[Dict]:
        """
        根据当前查询，选择最相关的记忆注入
        """
        all_memories = self.long_term + self.short_term
        if not all_memories:
            return []

        # 简单关键词匹配
        keywords = set(self._tokenize(query))
        scored = []
        for mem in all_memories:
            mem_text = mem['content'].lower()
            mem_keywords = set(self._tokenize(mem_text))
            score = len(keywords & mem_keywords)
            if score > 0:
                scored.append((score, mem))

        scored.sort(key=lambda x: x[0], reverse=True)
        top = [m for _, m in scored[:max_items]]
        self._log(f"injected {len(top)} memories for query: {query[:30]}")
        return top

    def _tokenize(self, text: str) -> List[str]:
        import re
        return re.findall(r'[a-z0-9_]{3,}', text.lower())

    def _load_memories(self):
        """从磁盘加载历史记忆"""
        # 简化的加载，生产环境应该做迁移和版本管理
        for level in ['short_term', 'long_term']:
            f = self.storage_path / f"{level}.json"
            if f.exists():
                try:
                    data = json.loads(f.read_text())
                    setattr(self, level, data)
                except Exception:
                    setattr(self, level, [])

    def _save_memories(self):
        """保存到磁盘"""
        for level in ['short_term', 'long_term']:
            f = self.storage_path / f"{level}.json"
            f.write_text(json.dumps(getattr(self, level), ensure_ascii=False, indent=2))

    # API: 添加记忆
    def add_memory(self, content: str, type_: str = 'note', source: str = 'system'):
        """添加一条记忆"""
        mem = {
            'id': self._gen_id(),
            'type': type_,
            'content': content,
            'source': source,
            'created_at': datetime.utcnow().isoformat() + 'Z'
        }
        self.long_term.append(mem)
        self._save_memories()
        return mem

    def _gen_id(self):
        import time
        return f"mem_{int(time.time()*1000)}_{len(self.long_term)}"
