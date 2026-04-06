"""---
name: remember
version: "1.0.0"
description: 记忆审查工具
author: ClawX Team
tags: ['memory', 'review', 'inspect']
commands: ["memory_review"]
---"""

"""
Week 13 - Remember
记忆审查工具

功能:
- 查看所有记忆
- 查看最近 N 条
- 按分类查看
- 按重要性分数过滤
- 记忆详情展示

命令:
- /memory_review --all
- /memory_review --recent 10
- /memory_review --category "work"
- /memory_review --min-score 0.8
"""

import json
from typing import Dict, List, Any, Optional


class MemoryReviewer:
    """记忆审查工具"""
    
    def __init__(self, agent):
        self.agent = agent
        self.name = "remember"
        self.version = "1.0.0"
    
    def review_all(self) -> Dict[str, Any]:
        """查看所有记忆"""
        memories = self._get_memories()
        return {
            'total': len(memories),
            'memories': memories,
            'summary': self._generate_summary(memories)
        }
    
    def review_recent(self, limit: int = 10) -> Dict[str, Any]:
        """查看最近 N 条"""
        memories = self._get_memories()
        recent = memories[-limit:] if len(memories) > limit else memories
        return {
            'total': len(memories),
            'shown': len(recent),
            'memories': recent
        }
    
    def review_by_category(self, category: str) -> Dict[str, Any]:
        """按分类查看"""
        memories = self._get_memories()
        filtered = [m for m in memories if m.get('category') == category]
        return {
            'category': category,
            'total': len(filtered),
            'memories': filtered
        }
    
    def review_by_score(self, min_score: float = 0.8) -> Dict[str, Any]:
        """按分数过滤（重要性）"""
        memories = self._get_memories()
        filtered = [m for m in memories if m.get('importance', 0) >= min_score]
        return {
            'min_score': min_score,
            'total': len(filtered),
            'memories': filtered
        }
    
    def _get_memories(self) -> List[Dict[str, Any]]:
        """从 agent 获取记忆列表"""
        try:
            if hasattr(self.agent, '_auto_memory') and self.agent._auto_memory:
                # 从 auto_memory 获取长期和短期记忆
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
        
        # 降级：空列表
        return []
    
    def _generate_summary(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """生成记忆摘要"""
        categories = {}
        total_importance = 0
        
        for mem in memories:
            cat = mem.get('category', 'uncategorized')
            categories[cat] = categories.get(cat, 0) + 1
            total_importance += mem.get('importance', 0)
        
        avg_importance = total_importance / len(memories) if memories else 0
        
        return {
            'categories': categories,
            'average_importance': round(avg_importance, 3),
            'oldest': memories[0].get('timestamp') if memories else None,
            'newest': memories[-1].get('timestamp') if memories else None
        }


def memory_review_command(args: Dict[str, Any], context: Any) -> str:
    """
    记忆审查命令处理函数
    
    Args:
        args: 命令参数
            --all: 查看所有记忆
            --recent <n>: 最近 N 条
            --category <cat>: 按分类查看
            --min-score <float>: 最小重要性分数
        context: 上下文对象（agent）
        
    Returns:
        JSON 格式的结果
    """
    agent = context
    
    # 创建审查器
    reviewer = MemoryReviewer(agent)
    
    # 执行命令
    try:
        if args.get('all'):
            result = reviewer.review_all()
        elif args.get('recent'):
            limit = int(args.get('recent', 10))
            result = reviewer.review_recent(limit)
        elif args.get('category'):
            category = args.get('category')
            result = reviewer.review_by_category(category)
        elif args.get('min_score'):
            min_score = float(args.get('min_score', 0.8))
            result = reviewer.review_by_score(min_score)
        else:
            # 默认显示最近 10 条
            result = reviewer.review_recent(10)
            result['note'] = '默认显示最近 10 条，使用 --all 查看全部'
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'error': str(e),
            'suggestions': [
                '检查 agent._auto_memory 是否初始化',
                '确认记忆存储路径有效',
                '查看日志获取详细错误信息'
            ]
        }, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """注册 remember 相关命令"""
    # 注意：这个函数会在 week13_patch.py 中被调用
    # 实际注册在 apply_week13_patch_to_instance 中进行
    pass


# 测试代码
if __name__ == "__main__":
    print("Memory Reviewer 测试")
    print("=" * 60)
    
    # 模拟 agent
    class MockAgent:
        pass
    
    agent = MockAgent()
    reviewer = MemoryReviewer(agent)
    
    print("\n1. 查看所有记忆（空）:")
    result = reviewer.review_all()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    print("\n2. 查看最近 5 条（空）:")
    result = reviewer.review_recent(5)
    print(json.dumps(result, indent=2, ensure_ascii=False))
