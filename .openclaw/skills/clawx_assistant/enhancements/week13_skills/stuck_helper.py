"""---
name: stuck_helper
version: "1.0.0"
description: 卡住求助工具
author: ClawX Team
tags: ['help', 'stuck', 'assistance']
commands: ["stuck_help"]
---"""

"""
Week 13 - Stuck Helper
卡住求助工具

功能:
- 提供帮助建议
- 分析当前上下文
- 推荐下一步行动
- 常见卡住场景解决方案

命令:
- /stuck_help
- /stuck_help --hint "错误信息"
- /stuck_help --context "任务描述"
"""

import json
from typing import Dict, Any, List


class StuckHelper:
    """卡住求助工具"""
    
    def __init__(self):
        self.name = "stuck_helper"
        self.version = "1.0.0"
        self.common_scenarios = {
            'permission_denied': {
                'pattern': ['permission denied', '权限不足', 'EACCES'],
                'suggestions': [
                    '检查文件/目录权限',
                    '使用 sudo 提升权限',
                    '确认当前用户有读写执行权限'
                ]
            },
            'syntax_error': {
                'pattern': ['SyntaxError', 'invalid syntax'],
                'suggestions': [
                    '检查括号、引号是否匹配',
                    '确认 Python/Shell 语法正确',
                    '使用 linter 工具检查代码'
                ]
            },
            'import_error': {
                'pattern': ['ModuleNotFoundError', 'ImportError', 'No module named'],
                'suggestions': [
                    '确认依赖包已安装：pip install <package>',
                    '检查 Python 路径设置',
                    '使用 uv 管理依赖'
                ]
            },
            'network_error': {
                'pattern': ['Connection refused', 'timeout', 'Network is unreachable'],
                'suggestions': [
                    '检查网络连接',
                    '确认服务是否启动',
                    '检查防火墙配置'
                ]
            },
            'disk_full': {
                'pattern': ['No space left on device', 'disk full', '磁盘已满'],
                'suggestions': [
                    '清理临时文件：rm -rf /tmp/*',
                    '检查磁盘使用：df -h',
                    '扩展磁盘容量或清理日志'
                ]
            }
        }
    
    def analyze_hint(self, hint: str) -> Dict[str, Any]:
        """分析错误提示"""
        hint_lower = hint.lower()
        matches = []
        
        for scenario, info in self.common_scenarios.items():
            for pattern in info['pattern']:
                if pattern.lower() in hint_lower:
                    matches.append({
                        'scenario': scenario,
                        'matched_pattern': pattern,
                        'suggestions': info['suggestions']
                    })
                    break
        
        if matches:
            return {
                'input': hint,
                'matches': matches,
                'suggestion_count': sum(len(m['suggestions']) for m in matches)
            }
        else:
            return {
                'input': hint,
                'matches': [],
                'general_suggestions': [
                    '分解任务，逐步排查',
                    '查看相关日志文件',
                    '使用调试工具单步执行',
                    '搜索错误信息关键词',
                    '询问更具体的上下文'
                ]
            }
    
    def get_general_help(self) -> Dict[str, Any]:
        """获取通用帮助"""
        return {
            'title': 'Stuck Helper - 卡住求助',
            'description': '当你不知道下一步该怎么做时使用',
            'usage': [
                '/stuck_help - 显示此帮助',
                '/stuck_help --hint "错误信息" - 分析具体错误',
                '/stuck_help --context "任务描述" - 基于任务上下文提供建议'
            ],
            'common_scenarios': list(self.common_scenarios.keys()),
            'tips': [
                '提供尽可能详细的错误信息',
                '说明你尝试过的解决方法',
                '描述期望的结果和实际结果的差异'
            ]
        }


def stuck_help_command(args: Dict[str, Any], context: Any) -> str:
    """
    卡住求助命令处理函数
    
    Args:
        args: 命令参数
            --hint <str>: 错误提示/错误信息
            --context <str>: 任务上下文描述
        context: 上下文对象（agent）
        
    Returns:
        JSON 格式的结果
    """
    helper = StuckHelper()
    
    try:
        hint = args.get('hint')
        context_desc = args.get('context')
        
        if hint:
            # 分析具体错误提示
            result = helper.analyze_hint(hint)
            if context_desc:
                result['context'] = context_desc
                result['suggestions'].append({
                    'based_on_context': '基于你的任务描述，建议：',
                    'steps': [
                        '重新审视任务需求',
                        '检查是否有遗漏的前置条件',
                        '参考类似任务的实现方式'
                    ]
                })
        elif context_desc:
            # 仅基于上下文
            result = {
                'context': context_desc,
                'suggestions': [
                    '将大任务拆分成小步骤',
                    '先实现最小可行版本',
                    '使用 /plan 或 /simplify 重新规划',
                    '查阅相关文档和示例'
                ]
            }
        else:
            # 显示通用帮助
            result = helper.get_general_help()
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'error': str(e),
            'suggestions': ['请提供更多信息，如错误提示或任务描述']
        }, indent=2, ensure_ascii=False)


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """占位函数，实际注册在 week13_patch.py 中进行"""
    pass


if __name__ == "__main__":
    print("Stuck Helper 测试")
    print("=" * 60)
    
    helper = StuckHelper()
    
    print("\n1. 分析常见错误:")
    result = helper.analyze_hint("Permission denied: /etc/passwd")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    print("\n2. 通用帮助:")
    result = helper.get_general_help()
    print(json.dumps(result, indent=2, ensure_ascii=False))
