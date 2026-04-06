"""
Week 9 真实执行测试

测试 Agent 是否真的调用了主 Agent 的命令（而非返回模拟数据）
"""

import sys
import traceback

def test_real_execution():
    print("=" * 60)
    print(" Week 9 真实执行验证")
    print("=" * 60)

    base_path = '/home/qiu/Git -project/claw-x'
    sys.path[:0] = [
        base_path,
        f"{base_path}/claude_code/analysis",
        f"{base_path}/week5_enhancements",
        f"{base_path}/week6_enhancements",
        f"{base_path}/week7_enhancements",
        f"{base_path}/week9_enhancements",
    ]

    from clawx_integration import EnhancedSuXiao
    from week5_enhancements.week5_patch import apply_week5_patch
    from week6_enhancements.week6_patch import apply_week6_patch
    from week7_enhancements.week7_patch import apply_week7_patch
    from week9_enhancements.week9_patch import apply_week9_patch

    apply_week5_patch(EnhancedSuXiao, EnhancedSuXiao)
    apply_week6_patch(EnhancedSuXiao, EnhancedSuXiao)
    apply_week7_patch(EnhancedSuXiao, EnhancedSuXiao)
    apply_week9_patch(EnhancedSuXiao, EnhancedSuXiao)

    agent = EnhancedSuXiao()

    # 确保 orchestrator 可用
    assert hasattr(agent, '_orchestrator'), "Orchestrator 未初始化"
    orch = agent._orchestrator

    print("\n1️⃣  ExploreAgent 真实执行测试")
    print("-" * 40)
    explore = orch.agents.get('explore')
    if explore:
        result = explore.execute("搜索 python 代码", {"some": "context"})
        print(f"  返回类型: {type(result)}")
        print(f"  包含键: {list(result.keys())}")
        print(f"  findings 数量: {len(result.get('findings', []))}")
        if result.get('findings'):
            first = result['findings'][0]
            print(f"  第一条 finding 结构: {list(first.keys())}")
            # 确认搜索真的执行了（返回结果不应为空）
            if 'result' in first or 'keyword' in first:
                print("  ✅ ExploreAgent 似乎执行了真实搜索")
            else:
                print("  ⚠️  ExploreAgent 返回内容较少，可能搜索无结果")
        else:
            print("  ⚠️  findings 为空")
    else:
        print("  ❌ ExploreAgent 未注册")

    print("\n2️⃣  PlanAgent 真实执行测试")
    print("-" * 40)
    plan_agent = orch.agents.get('plan')
    if plan_agent:
        result = plan_agent.execute("设计一个 Flask 应用架构", {"some": "context"})
        print(f"  返回类型: {type(result)}")
        print(f"  包含键: {list(result.keys())}")
        steps = result.get('steps', [])
        print(f"  步骤数量: {len(steps)}")
        if len(steps) > 0:
            print(f"  第一步: {steps[0]}")
            print("  ✅ PlanAgent 返回了计划")
        else:
            print("  ⚠️  没有步骤，可能 planner 未产生结果")
    else:
        print("  ❌ PlanAgent 未注册")

    print("\n3️⃣  VerifyAgent 真实执行测试")
    print("-" * 40)
    verify = orch.agents.get('verify')
    if verify:
        # 带代码验证
        result = verify.execute("验证代码", {
            'code': 'def hello():\n    return "world"',
            'completed': True
        })
        print(f"  返回类型: {type(result)}")
        print(f"  包含键: {list(result.keys())}")
        print(f"  passed: {result.get('passed')}")
        print(f"  checks: {result.get('checks')}")
        if result.get('checks'):
            print("  ✅ VerifyAgent 执行了检查")
    else:
        print("  ❌ VerifyAgent 未注册")

    print("\n" + "=" * 60)
    print(" ✅ 真实执行验证完成")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_real_execution()
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        traceback.print_exc()
        sys.exit(1)
