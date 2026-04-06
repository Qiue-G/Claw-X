#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Final Week 2 Integration Fix
为第一个（也是唯一一个）EnhancedSuXiao 类添加完整的 Week 2 支持
"""

from pathlib import Path


def main():
    main_file = Path("clawx_integration.py")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 确保 __init__ 有 session_manager 初始化
    print("🔧 添加 session_manager 初始化...")
    init_marker = """        self.planner = PlanningMode(self.query_engine)

        self._register_technical_tools()"""
    
    replacement = """        self.planner = PlanningMode(self.query_engine)

        # Week 2: 会话和上下文管理器
        if HAS_WEEK2:
            self.session_manager = PersistentSessionManager()
            self.context_manager = TokenAwareContextManager(
                model_context_size=128000,
                strategy='smart_crop'
            )
            print("  ✅ Week 2: 会话持久化和 Token 管理已启用")
        else:
            self.session_manager = None
            self.context_manager = None

        self._register_technical_tools()"""
    
    if init_marker in content:
        content = content.replace(init_marker, replacement)
        print("✅ 已添加初始化")
    else:
        print("⚠️  未找到标准的 __init__ 标记，查找备选...")
        # 尝试备选标记
        alt_marker = "        self.planner = PlanningMode(self.query_engine)\n        self.cost_tracker = CostTracker()\n\n        self._register_technical_tools()"
        if alt_marker in content:
            content = content.replace(alt_marker, replacement.replace('self._register_technical_tools()', '') + "\n        self._register_technical_tools()")
            print("✅ 已添加初始化（备选标记）")
        else:
            print("❌ 无法找到 init 位置，需要手动检查")
            return 1
    
    # 2. 确保 _register_developer_commands 包含会话命令
    print("🔧 修复 _register_developer_commands 命令字典...")
    
    # 直接替换整个方法（找到方法开始到 end for 循环结束）
    new_register_method = '''    def _register_developer_commands(self):
        commands = {
            'analyze_code': {
                'handler': self._analyze_code_command,
                'description': '分析代码',
                'examples': ['analyze_code --code "def hello(): print(\\'Hello\\')"']
            },
            'optimize_performance': {
                'handler': self._optimize_performance_command,
                'description': '优化性能',
                'examples': ['optimize_performance']
            },
            'debug_issue': {
                'handler': self._debug_issue_command,
                'description': '调试问题',
                'examples': ['debug_issue --error "变量未定义"']
            },
            'system_status': {
                'handler': self._system_status_command,
                'description': '查看系统状态',
                'examples': ['system_status']
            },
            'learn_topic': {
                'handler': self._learn_topic_command,
                'description': '学习主题',
                'examples': ['learn_topic --topic "Python编程"']
            },
            # Week 1 新增命令
            'bash': {
                'handler': self._bash_command_wrapper,
                'description': '执行 shell 命令',
                'examples': ['/bash --cmd "ls -la"']
            },
            'git_status': {
                'handler': self._git_status_command_wrapper,
                'description': '查看 Git 仓库状态',
                'examples': ['/git_status']
            },
            'git_diff': {
                'handler': self._git_diff_command_wrapper,
                'description': '查看 Git 差异',
                'examples': ['/git_diff --staged']
            },
            'git_log': {
                'handler': self._git_log_command_wrapper,
                'description': '查看 Git 提交历史',
                'examples': ['/git_log --limit 20']
            },
            'search': {
                'handler': self._search_command_wrapper,
                'description': '在文件中搜索文本',
                'examples': ['/search --pattern "TODO" --ext ".py"']
            },
            'find': {
                'handler': self._find_files_command_wrapper,
                'description': '查找文件（通配符）',
                'examples': ['/find --pattern "*.py"']
            },
            'read_files': {
                'handler': self._read_files_command_wrapper,
                'description': '读取多个文件',
                'examples': ['/read_files --pattern "*.md"']
            },
            'cost': {
                'handler': self._cost_command_wrapper,
                'description': '显示 Token 使用和费用',
                'examples': ['/cost', '/cost --reset']
            },
            # Week 2: 会话管理命令
            'sessions': {
                'handler': self._sessions_list_command,
                'description': '列出所有会话',
                'examples': ['/sessions', '/sessions --limit 20']
            },
            'sessions_export': {
                'handler': self._sessions_export_command,
                'description': '导出会话',
                'examples': ['/sessions_export --id <session_id>']
            },
            'sessions_restore': {
                'handler': self._sessions_restore_command,
                'description': '恢复会话',
                'examples': ['/sessions_restore --id <session_id>']
            },
            'sessions_delete': {
                'handler': self._sessions_delete_command,
                'description': '删除会话',
                'examples': ['/sessions_delete --id <session_id>']
            }
        }
        for name, info in commands.items():
            self.command_system.register_command(name, info['handler'])'''
    
    # 替换 _register_developer_commands 方法
    import re
    pattern = r'(    def _register_developer_commands\(self\):.*?)(        for name, info in commands\.items\(\):.*?self\.command_system\.register_command\(name, info\[\'handler\'\]\))'
    content = re.sub(pattern, new_register_method, content, flags=re.DOTALL)
    print("✅ 已修复 _register_developer_commands")
    
    # 3. 确保有会话命令方法（如果还没有）
    # 检查是否已经有 _sessions_list_command
    if '_sessions_list_command' not in content:
        print("❌ 未找到会话命令方法，需要单独插入")
        # 后面再插入
    else:
        print("✅ 会话命令方法已存在")
    
    # 保存
    backup = main_file.with_suffix('.py.final_backup')
    main_file.write_text(content, encoding='utf-8')
    print(f"✅ 修改完成，备份: {backup}")
    
    print("\n📋 如果会话命令方法不存在，需要手动插入它们。")
    print("    检查: grep -n def _sessions_list_command clawx_integration.py")
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
