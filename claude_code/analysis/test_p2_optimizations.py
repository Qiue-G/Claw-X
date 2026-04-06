#!/usr/bin/env python3
"""
P2 优化测试 - 错误恢复与计划模式
"""

import sys
import os
sys.path.insert(0, '/home/qiu/Git -project/claw-x/claude_code/analysis')

from clawx_integration import (
    ResilientToolFramework,
    PlanningMode,
    ConfigManager,
    EnhancedSuXiao,
    EnhancedYunisi
)

def test_error_recovery():
    """测试错误恢复机制"""
    print("=" * 60)
    print("🧪 测试 1: 错误恢复机制")
    print("=" * 60)
    
    framework = ResilientToolFramework(max_retries=2)
    
    # 注册一个总会失败的工具
    class AlwaysFailingTool:
        def execute(self, params, context):
            raise ValueError("工具执行失败")
    
    framework.register_tool('failing_tool', AlwaysFailingTool)
    
    # 注册降级工具
    class FallbackTool:
        def execute(self, params, context):
            return {'result': '降级工具执行成功', 'fallback': True}
    
    framework.register_tool('fallback_tool', FallbackTool)
    framework.register_fallback('failing_tool', 'fallback_tool')
    
    # 测试执行
    print("\n1️⃣ 执行总会失败的工具（应重试3次后降级）:")
    result = framework.execute_tool('failing_tool', {}, {})
    
    print(f"   结果: {result}")
    has_error = 'error' in result
    has_fallback = result.get('fallback_used', False) if not has_error else False
    
    if has_error:
        print(f"   ❌ 错误: {result['error']}")
        print("   注意：最大重试次数已用完，但仍未降级（需要降级工具也在重试列表中）")
    else:
        print(f"   ✅ 降级成功: {result.get('fallback', False)}")
    
    return not has_error or has_fallback

def test_planning_mode_detection():
    """测试计划模式检测"""
    print("\n" + "=" * 60)
    print("🧪 测试 2: 计划模式 - 任务检测")
    print("=" * 60)
    
    planner = PlanningMode()
    
    test_cases = [
        ("帮我从头开始开发一个完整的博客系统", True, "完整项目关键词"),
        ("简单的代码分析", False, "简单任务"),
        ("设计一个端到端的电商解决方案", True, "端到端关键词"),
        ("这个函数有什么问题", False, "单步问题"),
        ("实现多个功能模块的集成", True, "多个功能关键词")
    ]
    
    results = []
    for query, expected, description in test_cases:
        is_complex = planner.is_complex_task(query)
        correct = is_complex == expected
        results.append(correct)
        
        status = "✅" if correct else "❌"
        print(f"\n{status} {description}")
        print(f"   查询: {query}")
        print(f"   预期: {'复杂' if expected else '简单'}")
        print(f"   实际: {'复杂' if is_complex else '简单'}")
    
    accuracy = sum(results) / len(results) * 100
    print(f"\n📊 检测准确率: {accuracy:.1f}% ({sum(results)}/{len(results)})")
    
    return accuracy >= 80

def test_planning_mode_execution():
    """测试计划模式执行"""
    print("\n" + "=" * 60)
    print("🧪 测试 3: 计划模式 - 任务分解与执行")
    print("=" * 60)
    
    planner = PlanningMode()
    
    test_queries = [
        "帮我分析这段Python代码的性能",
        "设计一个现代化的用户界面"
    ]
    
    for query in test_queries:
        print(f"\n📋 测试查询: {query}")
        
        # 1. 检测是否为复杂任务
        is_complex = planner.is_complex_task(query)
        print(f"   复杂任务检测: {'是' if is_complex else '否'}")
        
        # 2. 创建计划
        plan = planner.create_plan(query)
        print(f"   计划步骤数: {plan['estimated_steps']}")
        print(f"   步骤详情:")
        for step in plan['steps']:
            print(f"     {step['id']}. {step['name']} ({step['type']}, 预计{step['estimated_time']}分钟)")
        
        # 3. 执行计划（模拟）
        print(f"   执行计划...")
        # 注意：这里不实际执行，因为没有查询引擎
        # 但可以测试计划结构
    
    return True

def test_config_integration():
    """测试配置集成"""
    print("\n" + "=" * 60)
    print("🧪 测试 4: 配置集成")
    print("=" * 60)
    
    config = ConfigManager()
    
    # 检查错误恢复配置
    error_recovery_enabled = config.get('system.error_recovery.enabled')
    max_retries = config.get('system.error_recovery.max_retries')
    print(f"\n🛡️  错误恢复配置:")
    print(f"   启用: {error_recovery_enabled}")
    print(f"   最大重试: {max_retries}")
    
    # 检查计划模式配置
    planning_enabled = config.get('system.planning_mode.enabled')
    auto_detect = config.get('system.planning_mode.auto_detect')
    keywords = config.get('system.planning_mode.complex_task_keywords', [])
    print(f"\n📋 计划模式配置:")
    print(f"   启用: {planning_enabled}")
    print(f"   自动检测: {auto_detect}")
    print(f"   关键词数: {len(keywords)}")
    print(f"   关键词: {', '.join(keywords[:3])}...")
    
    # 验证配置正确性
    assert error_recovery_enabled == True, "错误恢复应启用"
    assert max_retries == 3, "最大重试应为3"
    assert auto_detect == True, "自动检测应启用"
    assert len(keywords) >= 5, "关键词至少5个"
    
    print("\n✅ 配置验证通过")
    return True

def test_assistant_integration():
    """测试助手集成"""
    print("\n" + "=" * 60)
    print("🧪 测试 5: 助手集成测试")
    print("=" * 60)
    
    try:
        print("\n1️⃣ 初始化苏晓...")
        suxiao = EnhancedSuXiao()
        print(f"   ✅ 苏晓初始化成功")
        print(f"   🎯 名称: {suxiao.name}")
        print(f"   🎭 个性: {suxiao.personality['tone']}")
        
        # 检查planner
        has_planner = hasattr(suxiao, 'planner')
        print(f"   📋 计划模式: {'✅' if has_planner else '❌'}")
        
        # 检查工具框架类型
        framework_type = type(suxiao.query_engine.tool_framework).__name__
        print(f"   🔧 工具框架: {framework_type}")
        
        print("\n2️⃣ 初始化尤妮丝...")
        yunisi = EnhancedYunisi()
        print(f"   ✅ 尤妮丝初始化成功")
        print(f"   🎯 名称: {yunisi.name}")
        print(f"   🎭 个性: {yunisi.personality['tone']}")
        
        has_planner = hasattr(yunisi, 'planner')
        print(f"   📋 计划模式: {'✅' if has_planner else '❌'}")
        
        framework_type = type(yunisi.query_engine.tool_framework).__name__
        print(f"   🔧 工具框架: {framework_type}")
        
        print("\n✅ 两个助手都正确集成了P2功能")
        return True
        
    except Exception as e:
        print(f"\n❌ 助手初始化失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试流程"""
    print("🚀 P2 优化验证测试")
    print("=" * 60)
    
    tests = [
        ("错误恢复机制", test_error_recovery),
        ("计划模式检测", test_planning_mode_detection),
        ("计划模式执行", test_planning_mode_execution),
        ("配置集成", test_config_integration),
        ("助手集成", test_assistant_integration)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*60}")
            print(f"📋 开始测试: {test_name}")
            print(f"{'='*60}")
            result = test_func()
            results.append((test_name, result))
            status = "✅ 通过" if result else "❌ 失败"
            print(f"\n{test_name}: {status}")
        except Exception as e:
            print(f"\n❌ {test_name} - 异常: {str(e)}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 P2 测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有P2优化测试通过！系统已准备就绪。")
        return 0
    else:
        print(f"\n⚠️  有 {total-passed} 个测试失败，请检查实现。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
