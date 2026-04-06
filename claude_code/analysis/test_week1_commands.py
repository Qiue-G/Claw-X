#!/usr/bin/env python3
# -*- coding: utf-8 -*-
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
    
    # 检查是否安装了 git
    import subprocess
    try:
        subprocess.run(['git', '--version'], capture_output=True, timeout=5)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        print("  ⚠️  Git 未安装，跳过测试")
        print("✅ Git 命令测试已跳过（环境无Git）")
        return
    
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
    assert summary['input_tokens'] == 1500, "输入应为 1500"
    assert summary['output_tokens'] == 300, "输出应为 300"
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
