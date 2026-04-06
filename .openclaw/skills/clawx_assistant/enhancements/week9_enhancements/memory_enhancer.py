"""
Week 9: 记忆增强模块

在 Week 6/7 自动记忆系统基础上，增加：
- 智能记忆提取（识别长期价值信息）
- 记忆优先级管理（热/温/冷）
- 精准上下文注入（减少噪声）
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import re


class MemoryEnhancer:
    """
    记忆增强器

    职责:
    - 升级现有 AutoMemorySystem 的提取逻辑
    - 为记忆添加优先级标签
    - 提供更精准的注入查询
    """

    def __init__(self, auto_memory_system):
        """
        Args:
            auto_memory_system: Week 6/7 的 AutoMemorySystem 实例
        """
        self.memory = auto_memory_system
        self._priority_tags = {
            'hot': ['preference', 'config', '常用', '常用命令', '习惯'],
            'warm': ['project', '技术栈', '约定', '风格'],
            'cold': ['临时', '一次', '闲聊', '噪音']
        }

    def extract_with_priority(self, text: str, session_id: str) -> List[Dict]:
        """
        增强的记忆提取，自动标记优先级

        Returns:
            [{'content': str, 'priority': 'hot'|'warm'|'cold', 'tags': []}]
        """
        # 复用原始提取
        raw_memories = self.memory.extract_memories(text)

        enhanced = []
        for mem in raw_memories:
            priority = self._classify_priority(mem['content'])
            mem['priority'] = priority
            mem['tags'] = self._guess_tags(mem['content'])
            enhanced.append(mem)

        return enhanced

    def inject_for_task(self, task: str, max_items: int = 5) -> List[Dict]:
        """
        为特定任务注入最相关的记忆（减少噪声）

        策略:
        1. 优先 hot 类记忆
        2. 匹配任务关键词
        3. 避免临时性内容
        """
        # 从 AutoMemorySystem 的实际存储中获取（long_term 和 short_term）
        all_memories = []
        if hasattr(self.memory, 'long_term'):
            all_memories.extend(self.memory.long_term)
        if hasattr(self.memory, 'short_term'):
            all_memories.extend(self.memory.short_term)

        if not all_memories:
            return []

        # 1. 关键词匹配打分
        task_keywords = set(self._tokenize(task))
        scored = []
        for mem in all_memories:
            mem_keywords = set(self._tokenize(mem.get('content', '')))
            overlap = len(task_keywords & mem_keywords)
            if overlap > 0:
                score = overlap * (1.0 if mem.get('priority') != 'cold' else 0.2)
                scored.append((score, mem))

        # 2. 按得分降序，取前 N
        scored.sort(key=lambda x: x[0], reverse=True)
        top_memories = []
        for _, m in scored[:max_items]:
            # 确保返回的记忆有优先级和标签（如果没有，就计算）
            if 'priority' not in m:
                m['priority'] = enhancer._classify_priority(m['content'])
            if 'tags' not in m:
                m['tags'] = enhancer._guess_tags(m['content'])
            top_memories.append(m)

        return top_memories

    def _classify_priority(self, content: str) -> str:
        """简单优先级分类"""
        content_lower = content.lower()
        for tag in self._priority_tags['hot']:
            if tag in content_lower:
                return 'hot'
        for tag in self._priority_tags['warm']:
            if tag in content_lower:
                return 'warm'
        return 'cold'

    def _guess_tags(self, content: str) -> List[str]:
        """猜测内容的标签"""
        tags = []
        if re.search(r'\.py|python|代码', content, re.I):
            tags.append('code')
        if re.search(r'git|提交|分支|合并|pull|push', content, re.I):
            tags.append('git')
        if re.search(r'docker|容器|image|container|volume', content, re.I):
            tags.append('docker')
        if re.search(r'flask|django|fastapi|rest|api', content, re.I):
            tags.append('web')
        if re.search(r'测试|unittest|pytest|测试用例', content, re.I):
            tags.append('testing')
        if re.search(r'偏好|设置|喜欢|常用|习惯|别名', content, re.I):
            tags.append('preference')
        return tags

    def _tokenize(self, text: str) -> List[str]:
        """简单分词"""
        return re.findall(r'\\b[a-zA-Z0-9_]{2,}\\b', text.lower())


def enhance_auto_memory(main_agent):
    """
    将主 Agent 的自动记忆系统升级为增强版

    Args:
        main_agent: EnhancedSuXiao 或EnhancedYunisi
    """
    if not hasattr(main_agent, '_auto_memory') or main_agent._auto_memory is None:
        return False

    enhancer = MemoryEnhancer(main_agent._auto_memory)

    # 替换原 extractor: 原方法是 extract_memories
    if hasattr(main_agent._auto_memory, 'extract_memories'):
        original_extract = main_agent._auto_memory.extract_memories

        def enhanced_extract(text: str):
            raw = original_extract(text)
            enhanced = enhancer.extract_with_priority(text)
            # 合并：原始提取全部保留，只增加优先级
            for i, mem in enumerate(raw):
                if i < len(enhanced):
                    mem['priority'] = enhanced[i]['priority']
                    mem['tags'] = enhanced[i]['tags']
            return raw

        main_agent._auto_memory.extract_memories = enhanced_extract
    else:
        # 没有 extract_memories 方法，跳过
        pass

    # 替换原 injector，使用更精准的注入
    if hasattr(main_agent._auto_memory, 'inject_relevant_memories'):
        original_inject = main_agent._auto_memory.inject_relevant_memories

        def enhanced_inject(task: str, max_items: int = 5):
            # 先用精准注入
            precise = enhancer.inject_for_task(task, max_items)
            if precise:
                return precise
            # 回退到原始注入
            return original_inject(task, max_items)

        main_agent._auto_memory.inject_relevant_memories = enhanced_inject

    main_agent._log("🧠 记忆增强已激活: 优先级分类 + 精准注入")
    return True
