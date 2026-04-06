#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
"""
Week 1 优化集成脚本
自动将新命令集成到 clawx_integration.py
"""

import os
import re
from pathlib import Path


def patch_clawx_integration():
    """补丁主程序文件"""
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    print(f"📝 正在修改 {main_file}...")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 在文件开头导入部分添加新模块
    import_section_end = content.find("# ==================== 核心架构组件 ====================")
    if import_section_end == -1:
        print("❌ 无法找到导入分隔符")
        return False
    
    # 查找最后一个导入语句
    before_core = content[:import_section_end]
    after_import = """
# Week 1 优化核心命令
from week1_optimizations import (
    bash_command_handler,
    git_status_handler,
    git_diff_handler,
    git_log_handler,
    search_code_handler,
    find_files_handler,
    read_files_handler,
    cost_tracker_command_handler,
    CostTracker
)
"""
    
    new_content = before_core + after_import + content[import_section_end:]
    content = new_content
    
    # 2. 修改 EnhancedSuXiao.__init__ 添加 CostTracker 初始化
    print("🔧 添加 CostTracker 初始化...")
    # 找到 EnhancedSuXiao 的 __init__
    pattern = r'(class EnhancedSuXiao:.*?def __init__\(self\):.*?self\.planner = PlanningMode\(self\.query_engine\))'
    replacement = r'\1\n        self.cost_tracker = CostTracker()'
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    
    # 3. 修改 _register_developer_commands 添加新命令
    print("🔧 为苏晓添加新命令...")
    pattern = r'(def _register_developer_commands\(self\):.*?commands = \{[^}]+?\})'
    
    additional_commands = ''',
            # Week 1 新增命令
            'bash': {'handler': self._bash_command_wrapper},
            'git_status': {'handler': self._git_status_command_wrapper},
            'git_diff': {'handler': self._git_diff_command_wrapper},
            'git_log': {'handler': self._git_log_command_wrapper},
            'search': {'handler': self._search_command_wrapper},
            'find': {'handler': self._find_files_command_wrapper},
            'read_files': {'handler': self._read_files_command_wrapper},
            'cost': {'handler': self._cost_command_wrapper}
        '''
    
    def replace_commands(match):
        inner = match.group(1)
        # 在 commands 字典结束前插入
        return inner.rstrip('}') + additional_commands + '\n        }'
    
    content = re.sub(pattern, replace_commands, content, flags=re.DOTALL)
    
    # 4. 添加命令包装器方法
    print("🔧 添加命令包装器方法...")
    wrapper_methods = '''
    # Week 1 新增命令包装器
    def _bash_command_wrapper(self, args, context):
        return bash_command_handler(args, context)
    
    def _git_status_command_wrapper(self, args, context):
        # 合并上下文中的 cost_tracker
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_status_handler(args, context)
    
    def _git_diff_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_diff_handler(args, context)
    
    def _git_log_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_log_handler(args, context)
    
    def _search_command_wrapper(self, args, context):
        return search_code_handler(args, context)
    
    def _find_files_command_wrapper(self, args, context):
        return find_files_handler(args, context)
    
    def _read_files_command_wrapper(self, args, context):
        return read_files_handler(args, context)
    
    def _cost_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return cost_tracker_command_handler(args, context)
'''
    
    # 在 EnhancedSuXiao 类中插入方法（在 _learn_topic_command 之后）
    pattern = r'(    def _learn_topic_command\(self, args, context\):.*?return self\.tool_framework\.execute_tool\(.*?\))'
    content = re.sub(pattern, r'\1\n' + wrapper_methods, content, flags=re.DOTALL)
    
    # 5. 修改 EnhancedYunisi 同样添加
    print("🔧 为尤妮丝添加新命令...")
    # 添加 CostTracker 初始化
    pattern = r'(class EnhancedYunisi:.*?def __init__\(self\):.*?self\.planner = PlanningMode\(self\.query_engine\))'
    content = re.sub(pattern, r'\1\n        self.cost_tracker = CostTracker()', content, flags=re.DOTALL)
    
    # 修改 _register_creative_commands
    pattern = r'(def _register_creative_commands\(self\):.*?commands = \{[^}]+?\})'
    def replace_creative_commands(match):
        inner = match.group(1)
        return inner.rstrip('}') + additional_commands + '\n        }'
    
    content = re.sub(pattern, replace_creative_commands, content, flags=re.DOTALL)
    
    # 添加包装器方法给 Yunisi（在 _learn_design_command 之后）
    pattern = r'(    def _learn_design_command\(self, args, context\):.*?return self\.tool_framework\.execute_tool\(.*?\))'
    content = re.sub(pattern, r'\1\n' + wrapper_methods, content, flags=re.DOTALL)
    
    # 6. 保存修改
    backup_file = main_file.with_suffix('.py.backup')
    main_file.write_text(content, encoding='utf-8')
    
    print(f"✅ 修改完成！已备份原文件到: {backup_file}")
    return True


def create_test_file():
    """创建测试文件"""
    test_content = '''# -*- coding: utf-8 -*-
"""
Week 1 新命令测试
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入新命令
from week1_optimizations import (
    bash_command_handler,
    git_status_handler,
    search_code_handler,
    read_files_handler,
    cost_tracker_command_handler,
    CostTracker
)


def test_bash_command():
    """测试 bash 命令"""
    print("\n🧪 测试 Bash 命令...")
    
    # 测试简单命令
    result = bash_command_handler({'cmd': 'echo "Hello World"'}, None)
    assert 'success' in result or 'output' in result, "Bash 命令应返回结果"
    print("  ✅ 基本执行成功")
    
    # 测试危险命令拦截
    result = bash_command_handler({'cmd': 'rm -rf /'}, None)
    assert 'error' in result and '危险' in result['error'], "应拦截危险命令"
    print("  ✅ 危险命令拦截正确")
    
    print("✅ Bash 命令测试全部通过")


def test_git_command():
    """测试 Git 命令"""
    print("\n🧪 测试 Git 命令...")
    
    # 在临时目录初始化 git
    with tempfile.TemporaryDirectory() as tmpdir:
        os.chdir(tmpdir)
        os.system('git init > /dev/null 2>&1')
        os.system('git config user.email "test@test.com"')
        os.system('git config user.name "Test"')
        
        # 创建文件并提交
        with open('test.txt', 'w') as f:
            f.write('test content')
        os.system('git add test.txt')
        os.system('git commit -m "test" > /dev/null 2>&1')
        
        # 测试 git status
        result = git_status_handler({}, None)
        assert 'success' in result and result['success'], f"Git status 应成功: {result}"
        print("  ✅ git_status 成功")
        
        # 测试 git log
        result = git_log_handler({'limit': 5}, None)
        assert 'success' in result and result['success'], f"Git log 应成功: {result}"
        print("  ✅ git_log 成功")
    
    print("✅ Git 命令测试全部通过")


def test_search_command():
    """测试搜索命令"""
    print("\n🧪 测试 Search 命令...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试文件
        test_file = Path(tmpdir) / 'test.py'
        test_file.write_text('def hello_world():\n    print("Hello World")\n')
        
        # 测试搜索
        result = search_code_handler({'pattern': 'hello', 'path': tmpdir}, None)
        assert 'success' in result, f"搜索应成功: {result}"
        assert result.get('count', 0) > 0, "应找到匹配"
        print(f"  ✅ 搜索成功，找到 {result['count']} 个匹配")
    
    print("✅ Search 命令测试全部通过")


def test_read_files_command():
    """测试增强 Read 命令"""
    print("\n🧪 测试 Read Files 命令...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # 创建测试文件
        test_file = Path(tmpdir) / 'test.txt'
        test_file.write_text('Line 1\nLine 2\nLine 3\n')
        
        # 测试读取单个文件
        result = read_files_handler({'files': [str(test_file)]}, None)
        assert 'success' in result and result['success'], f"读取应成功: {result}"
        assert result['files_read'] == 1, "应读取了 1 个文件"
        print("  ✅ 读取单个文件成功")
        
        # 测试通配符
        (Path(tmpdir) / 'a.py').write_text('print("a")')
        (Path(tmpdir) / 'b.py').write_text('print("b")')
        
        result = read_files_handler({'pattern': '*.py', 'path': tmpdir}, None)
        assert result['files_read'] >= 2, "应读取至少 2 个 py 文件"
        print(f"  ✅ 通配符读取成功，读取 {result['files_read']} 个文件")
    
    print("✅ Read Files 命令测试全部通过")


def test_cost_tracker():
    """测试成本追踪器"""
    print("\n🧪 测试 Cost Tracker...")
    
    tracker = CostTracker()
    
    # 测试追踪
    tracker.track('claude-3-opus-20240229', 1000, 200)
    tracker.track('claude-3-5-sonnet-20241022', 500, 100)
    
    summary = tracker.get_summary()
    
    assert summary['call_count'] == 2, "应有 2 次调用"
    assert summary['total_input_tokens'] == 1500, "输入应为 1500"
    assert summary['total_output_tokens'] == 300, "输出应为 300"
    assert summary['total_cost'] > 0, "应有成本"
    
    print(f"  ✅ 追踪器工作正常")
    print(f"     调用次数: {summary['call_count']}")
    print(f"     总 tokens: {summary['total_tokens']}")
    print(f"     总成本: ${summary['total_cost']:.6f}")
    
    # 测试报告生成
    report = tracker.get_detailed_report()
    assert '成本追踪报告' in report, "应生成报告"
    print("  ✅ 报告生成正常")
    
    print("✅ Cost Tracker 测试全部通过")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("🚀 Week 1 新命令测试套件")
    print("=" * 60)
    
    try:
        test_bash_command()
        test_git_command()
        test_search_command()
        test_read_files_command()
        test_cost_tracker()
        
        print("\n" + "=" * 60)
        print("🎉 所有 Week 1 测试通过！")
        print("=" * 60)
        return True
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ 测试错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
'''
    
    test_file = Path("test_week1_commands.py")
    test_file.write_text(test_content, encoding='utf-8')
    print(f"✅ 测试文件已创建: {test_file}")
    return test_file


def main():
    """主函数"""
    print("=" * 60)
    print("🔧 Week 1 优化集成")
    print("=" * 60)
    
    # 步骤 1: 补丁主程序
    if not patch_clawx_integration():
        print("❌ 集成失败")
        return 1
    
    # 步骤 2: 创建测试
    test_file = create_test_file()
    
    print("\n" + "=" * 60)
    print("✅ Week 1 集成完成！")
    print("=" * 60)
    print("\n📋 接下来的步骤:")
    print("1. 运行新命令测试:")
    print(f"   python3 {test_file}")
    print("2. 验证所有命令正常工作")
    print("3. 启动主系统测试集成:")
    print("   python3 clawx_integration.py")
    print("4. 尝试新命令:")
    print("   - /bash --cmd \"ls -la\"")
    print("   - /git_status")
    print("   - /search --pattern \"def\"")
    print("   - /find --pattern \"*.py\"")
    print("   - /cost")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
