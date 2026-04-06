#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 2 修复脚本 - 精确恢复并添加功能
"""

import re
from pathlib import Path


def fix_week2_integration():
    """修复 Week 2 集成"""
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    print("📝 读取文件...")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 恢复 EnhancedSuXiao._register_developer_commands
    print("🔧 修复 EnhancedSuXiao._register_developer_commands...")
    
    # 找到方法开始
    pattern = r'(    def _register_developer_commands\(self\):.*?commands = \{)'
    match = re.search(pattern, content, re.DOTALL)
    if match:
        # 完整替换这个方法体
        new_method = '''    def _register_developer_commands(self):
        commands = {
            'analyze_code': {
                'handler': self._analyze_code_command,
                'description': '分析代码',
                'examples': ['analyze_code --code "def hello(): print(\'Hello\')"']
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
            self.command_system.register_command(name, info['handler'])
'''
        
        # 替换整个方法
        end_pattern = r'(    def _register_developer_commands\(self\):.*?)(        for name, info in commands\.items\(\):.*?self\.command_system\.register_command\(name, info\[\'handler\'\]\))'
        content = re.sub(end_pattern, new_method, content, flags=re.DOTALL)
        print("✅ EnhancedSuXiao 命令注册已修复")
    
    # 2. 同样修复 EnhancedYunisi._register_creative_commands
    print("🔧 修复 EnhancedYunisi._register_creative_commands...")
    pattern2 = r'(    def _register_creative_commands\(self\):.*?commands = \{)'
    match2 = re.search(pattern2, content, re.DOTALL)
    if match2:
        new_method_yunisi = '''    def _register_creative_commands(self):
        commands = {
            'generate_design': {
                'handler': self._generate_design_command,
                'description': '生成设计方案',
                'examples': ['generate_design --requirements "现代风格"']
            },
            'analyze_ux': {
                'handler': self._analyze_ux_command,
                'description': '分析用户体验',
                'examples': ['analyze_ux --interface "登录页面"']
            },
            'brainstorm_ideas': {
                'handler': self._brainstorm_ideas_command,
                'description': '头脑风暴',
                'examples': ['brainstorm_ideas --topic "新应用创意"']
            },
            'suggest_colors': {
                'handler': self._suggest_colors_command,
                'description': '推荐配色方案',
                'examples': ['suggest_colors --style "清新自然"']
            },
            'learn_design': {
                'handler': self._learn_design_command,
                'description': '学习设计知识',
                'examples': ['learn_design --topic "色彩理论"']
            },
            # Week 1 新增命令（同样的工具）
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
            self.command_system.register_command(name, info['handler'])
'''
        
        # 替换整个方法
        end_pattern2 = r'(    def _register_creative_commands\(self\):.*?)(        for name, info in commands\.items\(\):.*?self\.command_system\.register_command\(name, info\[\'handler\'\]\))'
        content = re.sub(end_pattern2, new_method_yunisi, content, flags=re.DOTALL)
        print("✅ EnhancedYunisi 命令注册已修复")
    
    # 3. 确保会话管理器初始化在 __init__ 中
    print("🔧 检查会话管理器初始化...")
    init_marker = "        self.planner = PlanningMode(self.query_engine)"
    if init_marker in content and "self.session_manager = PersistentSessionManager()" not in content:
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
            self.context_manager = None"""
        content = content.replace(init_marker, replacement)
        print("✅ 添加了会话管理器初始化")
    
    # 保存
    backup_file = main_file.with_suffix('.py.week2_fixed')
    main_file.write_text(content, encoding='utf-8')
    print(f"✅ 已保存修复后的文件，备份: {backup_file}")
    return True


def main():
    print("=" * 60)
    print("🔧 Week 2 精确修复")
    print("=" * 60)
    
    if fix_week2_integration():
        print("\\n✅ 修复完成！")
        print("\\n📋 下一步:")
        print("1. 运行测试: python3 test_week2_sessions.py")
        print("2. 启动系统: python3 clawx_integration.py")
        print("3. 测试命令: /sessions")
        return 0
    else:
        print("❌ 修复失败")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
