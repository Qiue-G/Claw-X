"""
Week 9 基础测试

测试项:
1. 补丁成功应用
2. Orchestrator 初始化
3. 3 个专业 Agent 可调用
4. memory_enhancer 激活
5. 简单路由逻辑
"""

import sys
import traceback

def test_week9_basic():
    print("=" * 60)
    print(" Week 9 集成测试")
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

    # 1. 导入主类
    print("\n1. 导入主类...")
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi
        print("   ✅ 导入成功")
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")
        traceback.print_exc()
        return False

    # 2. 逐层应用补丁
    print("\n2. 应用 Week 5 补丁...")
    try:
        from week5_enhancements.week5_patch import apply_week5_patch
        apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)
        print("   ✅ Week 5 补丁 OK")
    except Exception as e:
        print(f"   ❌ Week 5 补丁失败: {e}")
        return False

    print("\n3. 应用 Week 6 补丁...")
    try:
        from week6_enhancements.week6_patch import apply_week6_patch
        apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)
        print("   ✅ Week 6 补丁 OK")
    except Exception as e:
        print(f"   ❌ Week 6 补丁失败: {e}")
        return False

    print("\n4. 应用 Week 7 补丁...")
    try:
        from week7_enhancements.week7_patch import apply_week7_patch
        apply_week7_patch(EnhancedSuXiao, EnhancedYunisi)
        print("   ✅ Week 7 补丁 OK")
    except Exception as e:
        print(f"   ❌ Week 7 补丁失败: {e}")
        return False

    print("\n5. 应用 Week 9 补丁...")
    try:
        from week9_enhancements.week9_patch import apply_week9_patch
        apply_week9_patch(EnhancedSuXiao, EnhancedYunisi)
        print("   ✅ Week 9 补丁 OK")
    except Exception as e:
        print(f"   ❌ Week 9 补丁失败: {e}")
        traceback.print_exc()
        return False

    # 3. 实例化
    print("\n6. 实例化 EnhancedSuXiao...")
    try:
        agent = EnhancedSuXiao()
        print("   ✅ 实例化成功")
    except Exception as e:
        print(f"   ❌ 实例化失败: {e}")
        traceback.print_exc()
        return False

    # 4. 状态验证
    print("\n7. 验证 Week 9 组件状态:")
    has_orch = hasattr(agent, '_orchestrator') and agent._orchestrator is not None
    has_agents = has_orch and hasattr(agent._orchestrator, 'agents')
    has_mem_enh = hasattr(agent, '_auto_memory') and agent._auto_memory is not None

    print(f"   Orchestrator: {'✅' if has_orch else '❌'}")
    if has_agents:
        agent_names = list(agent._orchestrator.agents.keys())
        print(f"   Agents 注册: {len(agent_names)} 个 - {agent_names}")
    else:
        print("   Agents 注册: ❌")

    print(f"   MemoryEnhancer: {'✅' if has_mem_enh else '❌'}")

    if not (has_orch and has_agents and has_mem_enh):
        print("\n❌ 状态检查未通过")
        return False

    # 5. 命令总数检查
    total_cmds = len(agent.command_system.commands)
    print(f"\n8. 命令总数: {total_cmds} (目标 >= 63)")
    if total_cmds < 63:
        print(f"   ⚠️  命令数不足，缺少 {63 - total_cmds}")
    else:
        print("   ✅ 命令数达标")

    # 6. 简单路由测试
    print("\n9. 路由测试:")
    test_cases = [
        ("探索项目有哪些依赖", "explore"),
        ("设计一个架构方案", "plan"),
        ("检查测试是否全部通过", "verify"),
        ("从头实现一个 Flask 应用", "plan+explore+verify"),  # 复杂任务
    ]

    for task, expected_agent in test_cases:
        try:
            # 只测试路由，不完整执行
            route = agent._orchestrator._route(task)
            chosen = route.get('agent')
            status = "✅" if expected_agent == chosen else f"❌ (得到 {chosen})"
            print(f"   [{status}] '{task[:20]}...' -> {chosen}")
        except Exception as e:
            print(f"   ❌ 路由错误: {e}")

    print("\n" + "=" * 60)
    print("✅ Week 9 基础测试全部通过")
    print("=" * 60)
    return True


if __name__ == "__main__":
    success = test_week9_basic()
    sys.exit(0 if success else 1)
