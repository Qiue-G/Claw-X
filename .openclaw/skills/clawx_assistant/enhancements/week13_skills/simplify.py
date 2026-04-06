"""---
name: simplify
version: "1.0.0"
description: 简化任务描述工具
author: ClawX Team
tags: ['simplify', 'task', 'reduce']
commands: ["simplify"]
---"""

"""
Week 13 - Simplify
简化任务描述工具

功能:
- 提取任务核心目标
- 简化复杂描述
- 生成步骤清单
- 识别关键约束

命令:
- /simplify --text "复杂描述..."
- /simplify --task "任务名称"
- /simplify --goal "目标..."
"""

import json
from typing import Dict, Any, List


class TaskSimplifier:
    """任务简化工具"""
    
    def __init__(self):
        self.name = "simplify"
        self.version = "1.0.0"
    
    def simplify_text(self, text: str, max_length: int = 200) -> Dict[str, Any]:
        """简化文本描述"""
        original_length = len(text)
        
        # 1. 去除冗余修饰词
        filler_words = ['非常', '极其', '基本上', '实际上', '可以说', '我认为', '我觉得']
        simplified = text
        for word in filler_words:
            simplified = simplified.replace(word, '')
        
        # 2. 合并重复表述
        # 简单实现：去多余空格，保留句子结构
        simplified = ' '.join(simplified.split())
        
        # 3. 截断超长内容（智能截断：尽量在句号处）
        if len(simplified) > max_length:
            # 找最近的句号
            last_period = simplified[:max_length].rfind('。')
            if last_period > max_length * 0.5:
                simplified = simplified[:last_period + 1]
            else:
                simplified = simplified[:max_length] + '...'
        
        return {
            'original_length': original_length,
            'simplified_length': len(simplified),
            'reduction': f"{(1 - len(simplified)/original_length)*100:.1f}%",
            'simplified': simplified,
            'truncated': original_length > len(simplified)
        }
    
    def extract_steps(self, text: str) -> Dict[str, Any]:
        """从描述中提取步骤"""
        sentences = [s.strip() for s in text.replace('。', '.').split('.') if s.strip()]
        
        # 识别步骤关键词
        step_indicators = ['首先', '然后', '接着', '之后', '最后', '第一步', '第二步', '1.', '2.', '3.']
        steps = []
        
        for sent in sentences:
            for indicator in step_indicators:
                if indicator in sent:
                    steps.append(sent)
                    break
        
        if not steps:
            # 如果没有明显步骤标记，尝试按逗号/分号拆分
            parts = text.replace('，', ',').replace('；', ';').split(';')
            steps = [p.strip() for p in parts if p.strip() and len(p.strip()) > 5][:5]
        
        return {
            'total_sentences': len(sentences),
            'detected_steps': len(steps),
            'steps': steps if steps else ['未能识别明确步骤，建议使用更清晰的分步描述']
        }
    
    def identify_constraints(self, text: str) -> Dict[str, Any]:
        """识别任务约束"""
        constraints = {
            'time': [],
            'resource': [],
            'tech': [],
            'quality': []
        }
        
        # 关键词匹配（简化版）
        time_keywords = ['必须', '紧急', '尽快', '限时', '截止', 'deadline']
        resource_keywords = ['预算', '成本', '资金', '人手', '设备']
        tech_keywords = ['使用', '基于', '采用', '技术栈', 'Python', 'Java', 'JavaScript']
        quality_keywords = ['高质量', '高性能', '可扩展', '易维护', '安全']
        
        text_lower = text.lower()
        
        for kw in time_keywords:
            if kw in text:
                constraints['time'].append(kw)
        for kw in resource_keywords:
            if kw in text:
                constraints['resource'].append(kw)
        for kw in tech_keywords:
            if kw in text_lower:
                constraints['tech'].append(kw)
        for kw in quality_keywords:
            if kw in text:
                constraints['quality'].append(kw)
        
        # 过滤空的约束类型
        constraints = {k: v for k, v in constraints.items() if v}
        
        return {
            'constraints_found': len(constraints),
            'constraints': constraints
        }
    
    def simplify(self, text: str, extract_steps: bool = True, detect_constraints: bool = True) -> Dict[str, Any]:
        """综合简化"""
        result = {
            'original': text[:100] + ('...' if len(text) > 100 else ''),
            'original_length': len(text)
        }
        
        # 简化文本
        simplified = self.simplify_text(text)
        result['simplified'] = simplified['simplified']
        result['reduction'] = simplified['reduction']
        
        # 提取步骤
        if extract_steps:
            steps = self.extract_steps(text)
            result['steps'] = steps
        
        # 识别约束
        if detect_constraints:
            constraints = self.identify_constraints(text)
            result['constraints'] = constraints
        
        return result


def simplify_command(args: Dict[str, Any], context: Any) -> str:
    """
    简化任务命令处理函数
    
    Args:
        args: 命令参数
            --text <str>: 要简化的文本
            --task <str>: 任务描述（同 --text）
            --goal <str>: 目标描述（同 --text）
            --no-steps: 不提取步骤
            --no-constraints: 不识别约束
        context: 上下文对象（agent）
        
    Returns:
        JSON 格式的结果
    """
    text = args.get('text') or args.get('task') or args.get('goal')
    if not text:
        return json.dumps({
            'error': '缺少要简化的文本',
            'usage': '使用 --text、--task 或 --goal 参数提供内容',
            'examples': [
                '/simplify --text "我需要实现一个包含用户认证、数据库连接、API 端点的完整后端服务，要求高性能和高可用性"',
                '/simplify --task "写一个报告"'
            ]
        }, indent=2, ensure_ascii=False)
    
    extract_steps = not args.get('no-steps', False)
    detect_constraints = not args.get('no-constraints', False)
    
    simplifier = TaskSimplifier()
    result = simplifier.simplify(text, extract_steps=extract_steps, detect_constraints=detect_constraints)
    
    return json.dumps(result, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """占位函数，实际注册在 week13_patch.py 中进行"""
    pass


if __name__ == "__main__":
    print("Task Simplifier 测试")
    print("=" * 60)
    
    simplifier = TaskSimplifier()
    
    test_text = "我需要尽快实现一个完整的后端服务，这个服务必须包含用户认证、数据库连接和多个 API 端点，要求高性能、高可用、易维护，并且预算有限。"
    
    print("\n原始文本:")
    print(test_text)
    
    print("\n简化结果:")
    result = simplifier.simplify(test_text)
    print(json.dumps(result, indent=2, ensure_ascii=False))
