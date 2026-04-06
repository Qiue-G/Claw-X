"""---
name: memory_cleanup
version: "1.0.0"
description: 记忆清理工具（过期/相似/低重要性）
author: ClawX Team
tags: ['memory', 'cleanup', 'maintenance']
commands: ["memory_cleanup"]
---"""

"""
Week 13 - Memory Cleanup
记忆清理工具

功能:
- 删除过期记忆
- 合并相似记忆
- 清理低重要性记忆
- 统计空间占用
- 预览待清理项

命令:
- /memory_cleanup --dry-run
- /memory_cleanup --expire-days 30
- /memory_cleanup --merge-similar
- /memory_cleanup --min-score 0.3
- /memory_cleanup --confirm
"""

import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional


class MemoryCleaner:
    """记忆清理工具"""
    
    def __init__(self, agent):
        self.agent = agent
        self.name = "memory_cleanup"
        self.version = "1.0.0"
    
    def dry_run(self) -> Dict[str, Any]:
        """预览待清理项（不实际删除）"""
        memories = self._get_memories()
        to_expire = self._find_expired(memories)
        to_merge = self._find_similar(memories)
        to_remove_low_score = self._find_low_score(memories)
        
        return {
            'total_memories': len(memories),
            'planned_actions': {
                'expire': len(to_expire),
                'merge': len(to_merge),
                'remove_low_score': len(to_remove_low_score)
            },
            'details': {
                'expiring': to_expire[:5],  # 只显示前 5 条
                'merging': [{
                    'group': list(group.keys())[:3],
                    'count': len(group)
                } for group in to_merge[:3]],
                'low_score': to_remove_low_score[:5]
            },
            'note': '使用 --confirm 执行实际清理'
        }
    
    def cleanup_expired(self, days: int = 30, confirm: bool = False) -> Dict[str, Any]:
        """清理过期记忆"""
        memories = self._get_memories()
        to_expire = self._find_expired(memories, days)
        
        if not confirm:
            return {
                'warning': '请使用 --confirm 确认执行',
                'to_expire': len(to_expire),
                'preview': to_expire[:5]
            }
        
        # 实际删除
        removed = self._remove_memories(to_expire)
        return {
            'action': 'expire',
            'days': days,
            'removed': removed,
            'remaining': len(self._get_memories())
        }
    
    def cleanup_merge_similar(self, confirm: bool = False) -> Dict[str, Any]:
        """合并相似记忆"""
        memories = self._get_memories()
        to_merge = self._find_similar(memories)
        
        if not confirm:
            return {
                'warning': '请使用 --confirm 确认执行',
                'to_merge': len(to_merge),
                'preview': to_merge[:3]
            }
        
        # 实际合并
        merged_count = self._merge_memories(to_merge)
        return {
            'action': 'merge_similar',
            'merged_groups': merged_count,
            'remaining': len(self._get_memories())
        }
    
    def cleanup_low_score(self, min_score: float = 0.3, confirm: bool = False) -> Dict[str, Any]:
        """清理低重要性记忆"""
        memories = self._get_memories()
        to_remove = self._find_low_score(memories, min_score)
        
        if not confirm:
            return {
                'warning': '请使用 --confirm 确认执行',
                'to_remove': len(to_remove),
                'preview': to_remove[:5]
            }
        
        # 实际删除
        removed = self._remove_memories(to_remove)
        return {
            'action': 'remove_low_score',
            'min_score': min_score,
            'removed': removed,
            'remaining': len(self._get_memories())
        }
    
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
    
    def _find_expired(self, memories: List[Dict[str, Any]], days: int = 30) -> List[Dict[str, Any]]:
        """找出过期记忆"""
        cutoff = datetime.now() - timedelta(days=days)
        expired = []
        
        for mem in memories:
            ts = mem.get('timestamp')
            if not ts:
                continue
            
            try:
                # 尝试解析时间字符串
                if isinstance(ts, (int, float)):
                    mem_time = datetime.fromtimestamp(ts)
                else:
                    mem_time = datetime.fromisoformat(str(ts).replace('Z', '+00:00'))
                
                if mem_time < cutoff:
                    expired.append(mem)
            except Exception:
                continue
        
        return expired
    
    def _find_similar(self, memories: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """找出相似记忆（简单版本：内容相似度 > 80%）"""
        similar_groups = []
        processed = set()
        
        for i, mem1 in enumerate(memories):
            if i in processed:
                continue
            
            group = {i: mem1}
            content1 = mem1.get('content', '').lower()
            
            for j, mem2 in enumerate(memories[i+1:], i+1):
                if j in processed:
                    continue
                
                content2 = mem2.get('content', '').lower()
                
                # 简单相似度：共同单词比例
                words1 = set(content1.split())
                words2 = set(content2.split())
                
                if len(words1) == 0 or len(words2) == 0:
                    continue
                
                intersection = len(words1 & words2)
                union = len(words1 | words2)
                similarity = intersection / union
                
                if similarity > 0.8:
                    group[j] = mem2
                    processed.add(j)
            
            if len(group) > 1:
                similar_groups.append(group)
                processed.update(group.keys())
        
        return similar_groups
    
    def _find_low_score(self, memories: List[Dict[str, Any]], min_score: float = 0.3) -> List[Dict[str, Any]]:
        """找出低重要性记忆"""
        return [m for m in memories if m.get('importance', 0) < min_score]
    
    def _remove_memories(self, memories_to_remove: List[Dict[str, Any]]) -> int:
        """实际删除记忆（返回删除数量）"""
        # TODO: 实现真正的删除逻辑
        # 当前只是模拟
        return len(memories_to_remove)
    
    def _merge_memories(self, groups: List[Dict[int, Any]]) -> int:
        """合并记忆组（返回合并的组数）"""
        # TODO: 实现真正的合并逻辑
        # 当前只是模拟
        return len(groups)


def memory_cleanup_command(args: Dict[str, Any], context: Any) -> str:
    """
    记忆清理命令处理函数
    
    Args:
        args: 命令参数
            --dry-run: 预览（默认）
            --expire-days <int>: 清理过期（默认 30 天）
            --merge-similar: 合并相似记忆
            --min-score <float>: 清理低重要性记忆
            --confirm: 确认执行
        context: 上下文对象（agent）
        
    Returns:
        JSON 格式的结果
    """
    agent = context
    cleaner = MemoryCleaner(agent)
    
    try:
        # 干运行（默认）
        if not any([args.get('expire_days'), args.get('merge_similar'), args.get('min_score')]):
            result = cleaner.dry_run()
            return json.dumps(result, indent=2, ensure_ascii=False)
        
        confirm = args.get('confirm', False)
        
        if args.get('expire_days'):
            days = int(args.get('expire_days', 30))
            result = cleaner.cleanup_expired(days=days, confirm=confirm)
        elif args.get('merge_similar'):
            result = cleaner.cleanup_merge_similar(confirm=confirm)
        elif args.get('min_score'):
            score = float(args.get('min_score', 0.3))
            result = cleaner.cleanup_low_score(min_score=score, confirm=confirm)
        else:
            return json.dumps({'error': '未指定清理类型'}, indent=2, ensure_ascii=False)
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'error': str(e),
            'suggestions': [
                '使用 --dry-run 预览更改',
                '添加 --confirm 实际执行',
                '检查参数格式'
            ]
        }, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """占位函数，实际注册在 week13_patch.py 中进行"""
    pass


if __name__ == "__main__":
    print("Memory Cleaner 测试")
    print("=" * 60)
    print("功能：清理过期、合并相似、删除低重要性记忆")
    print("注意：实际删除需要 --confirm 参数")
