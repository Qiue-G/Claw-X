"""---
name: memory_search
version: "1.0.0"
description: 记忆搜索工具（关键词/时间范围/语义）
author: ClawX Team
tags: ['memory', 'search', 'query']
commands: ["memory_search"]
---"""

"""
Week 13 - Memory Search
记忆搜索工具

功能:
- 关键词搜索
- 语义搜索（可选）
- 按时间范围过滤
- 结果相关性排序
- 高亮显示匹配内容

命令:
- /memory_search --query "关键词"
- /memory_search --semantic "语义描述"
- /memory_search --after "2026-01-01"
- /memory_search --before "2026-04-01"
- /memory_search --limit 20
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional


class MemorySearcher:
    """记忆搜索工具"""
    
    def __init__(self, agent):
        self.agent = agent
        self.name = "memory_search"
        self.version = "1.0.0"
    
    def search(self, query: str, limit: int = 20, **kwargs) -> Dict[str, Any]:
        """关键词搜索"""
        memories = self._get_memories()
        query_lower = query.lower()
        results = []
        
        for mem in memories:
            content = mem.get('content', '').lower()
            if query_lower in content:
                # 计算匹配度（简单计数）
                score = content.count(query_lower)
                mem_copy = mem.copy()
                mem_copy['_score'] = score
                # 高亮
                mem_copy['_highlight'] = self._highlight(content, query_lower)
                results.append(mem_copy)
        
        # 按匹配度排序
        results.sort(key=lambda x: x['_score'], reverse=True)
        
        return {
            'query': query,
            'total': len(results),
            'shown': min(limit, len(results)),
            'results': results[:limit]
        }
    
    def search_by_time(
        self,
        after: Optional[str] = None,
        before: Optional[str] = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """按时间范围搜索"""
        memories = self._get_memories()
        filtered = []
        
        for mem in memories:
            ts = mem.get('timestamp')
            if not ts:
                continue
            
            # 简化时间比较（假设 timestamp 是可比较的字符串或数字）
            if after and ts < after:
                continue
            if before and ts > before:
                continue
            filtered.append(mem)
        
        return {
            'after': after,
            'before': before,
            'total': len(filtered),
            'shown': min(limit, len(filtered)),
            'results': filtered[:limit]
        }
    
    def semantic_search(self, description: str, limit: int = 20) -> Dict[str, Any]:
        """
        语义搜索（简化版）
        实际应该调用嵌入模型或向量数据库
        这里先用关键词+fuzzy 模拟
        """
        # TODO: 集成真正的语义搜索
        # 暂时回退到关键词搜索
        return self.search(description, limit, semantic=True)
    
    def _get_memories(self) -> List[Dict[str, Any]]:
        """从 agent 获取记忆列表"""
        try:
            if hasattr(self.agent, '_auto_memory') and self.agent._auto_memory:
                long_term = getattr(self.agent._auto_memory, 'long_term', [])
                short_term = getattr(self.agent._auto_memory, 'short_term', [])
                memories = []
                
                for mem in long_term + short_term:
                    if isinstance(mem, dict):
                        memories.append(mem)
                    elif hasattr(mem, 'to_dict'):
                        memories.append(mem.to_dict())
                    else:
                        memories.append({'content': str(mem)})
                
                return memories
        except Exception:
            pass
        
        return []
    
    def _highlight(self, content: str, query: str) -> str:
        """高亮匹配文本"""
        # 简单实现：将 query 包裹在 ** 中
        pattern = re.compile(re.escape(query), re.IGNORECASE)
        return pattern.sub(f'**{query}**', content)


def memory_search_command(args: Dict[str, Any], context: Any) -> str:
    """
    记忆搜索命令处理函数
    
    Args:
        args: 命令参数
            --query <str>: 搜索关键词
            --semantic <str>: 语义搜索
            --after <date>: 时间下限
            --before <date>: 时间上限
            --limit <int>: 结果数量限制
        context: 上下文对象（agent）
        
    Returns:
        JSON 格式的结果
    """
    agent = context
    searcher = MemorySearcher(agent)
    
    try:
        if args.get('semantic'):
            query = args.get('semantic')
            result = searcher.semantic_search(query, limit=int(args.get('limit', 20)))
            result['mode'] = 'semantic'
        elif args.get('query'):
            query = args.get('query')
            result = searcher.search(query, limit=int(args.get('limit', 20)))
            result['mode'] = 'keyword'
        elif args.get('after') or args.get('before'):
            result = searcher.search_by_time(
                after=args.get('after'),
                before=args.get('before'),
                limit=int(args.get('limit', 20))
            )
            result['mode'] = 'time_range'
        else:
            return json.dumps({
                'error': '请提供搜索参数',
                'examples': [
                    '/memory_search --query "会议"',
                    '/memory_search --semantic "上周的讨论"',
                    '/memory_search --after "2026-04-01"'
                ]
            }, indent=2, ensure_ascii=False)
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'error': str(e),
            'suggestions': [
                '检查搜索参数格式',
                '确认记忆系统已初始化',
                '缩小搜索范围重试'
            ]
        }, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """占位函数，实际注册在 week13_patch.py 中进行"""
    pass


if __name__ == "__main__":
    print("Memory Searcher 测试")
    print("=" * 60)
    print("功能：关键词搜索、时间范围过滤、语义搜索（模拟）")
