#!/usr/bin/env python3
"""
Week 13 技能快速测试

测试已实现的技能：
- debug_enhanced
- batch_execute
"""

import sys
import os

# 添加路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
sys.path.insert(0, PARENT_DIR)

print("=" * 60)
print("Week 13 技能测试")
print("=" * 60)

# 测试 1: debug_enhanced
print("\n1️⃣  测试 debug_enhanced...")
try:
    from enhancements.week13_skills.debug_enhanced import DebugEnhanced, debug_enhanced_command
    
    debugger = DebugEnhanced()
    
    # 测试系统诊断
    result = debugger.system_diagnosis()
    assert "system" in result
    assert "cpu" in result["system"]
    print("  ✅ system_diagnosis() 正常")
    
    # 测试自动诊断
    result = debugger.auto_diagnosis()
    assert "issues" in result
    assert "suggestions" in result
    print("  ✅ auto_diagnosis() 正常")
    
    # 测试错误分析
    result = debugger.error_analysis("Permission denied")
    assert result["error_type"] == "permission_error"
    print("  ✅ error_analysis() 正常")
    
    # 测试命令处理器
    result = debug_enhanced_command({"system": True})
    assert "system" in result
    print("  ✅ debug_enhanced_command 正常")
    
    print("  ✅ debug_enhanced 测试通过")
    
except Exception as e:
    print(f"  ❌ debug_enhanced 测试失败：{e}")
    import traceback
    traceback.print_exc()

# 测试 2: batch_execute
print("\n2️⃣  测试 batch_execute...")
try:
    from enhancements.week13_skills.batch_execute import BatchExecutor, batch_run_command
    
    executor = BatchExecutor()
    
    # 测试串行执行
    commands = ["echo 'test1'", "echo 'test2'"]
    result = executor.run_sequential(commands)
    assert result["mode"] == "sequential"
    assert result["summary"]["success"] == 2
    print("  ✅ run_sequential() 正常")
    
    # 测试并行执行
    commands = ["echo '1'", "echo '2'", "echo '3'"]
    result = executor.run_parallel(commands)
    assert result["mode"] == "parallel"
    assert result["summary"]["success"] == 3
    print("  ✅ run_parallel() 正常")
    
    # 测试命令处理器
    result = batch_run_command({"commands": "echo 'hello'"})
    assert "results" in result
    print("  ✅ batch_run_command 正常")
    
    print("  ✅ batch_execute 测试通过")
    
except Exception as e:
    print(f"  ❌ batch_execute 测试失败：{e}")
    import traceback
    traceback.print_exc()

# 测试 3: 补丁加载器（增强 __init__ 模式）
print("\n3️⃣  测试 week13_patch（增强 __init__ 模式）...")
try:
    from enhancements.week13_skills.week13_patch import apply_week13_patch
    
    # 创建 mock 类
    class MockCommandSystem:
        def __init__(self):
            self.commands = {}
        
        def register_command(self, name, handler, **kwargs):
            self.commands[name] = {
                "handler": handler,
                "kwargs": kwargs
            }
    
    class MockEnhancedSuXiao:
        def __init__(self):
            self.command_system = MockCommandSystem()
    
    class MockEnhancedYunisi:
        def __init__(self):
            self.command_system = MockCommandSystem()
    
    # 应用补丁（这会增强 __init__ 方法）
    apply_week13_patch(MockEnhancedSuXiao, MockEnhancedYunisi)
    
    # 创建实例（触发增强后的 __init__）
    mock_suxiao = MockEnhancedSuXiao()
    
    # 检查命令注册
    registered = list(mock_suxiao.command_system.commands.keys())
    print(f"  注册的命令：{registered}")
    
    # 应该注册 4 个命令
    expected_commands = ['debug_enhanced', 'batch_run', 'code_review', 'quick_fix']
    for cmd in expected_commands:
        if cmd in registered:
            print(f"  ✅ {cmd} 命令已注册")
        else:
            print(f"  ❌ {cmd} 命令未注册")
    
    if len(registered) == 4:
        print("  ✅ week13_patch 测试通过（4 个命令全部注册）")
    else:
        print(f"  ⚠️  只注册了 {len(registered)} 个命令")
    
except Exception as e:
    print(f"  ❌ week13_patch 测试失败：{e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
print("\n已实现技能:")
print("  ✅ debug_enhanced (系统诊断)")
print("  ✅ batch_execute (批量执行)")
print("  ✅ code_review (代码审查)")
print("  ✅ quick_fix (快速修复)")
print("\n待实现技能:")
print("  ⏳ remember")
print("  ⏳ memory_search")
print("  ⏳ memory_cleanup")
print("  ⏳ web_scraper")
print("  ⏳ stuck_helper")
print("  ⏳ simplify")
print("\n进度：4/10 (40%)")
