"""
Week 7 补丁模块 - 生产就绪增强

功能:
1. 并发安全锁 (threading.Lock)
2. MCP 内置服务同步激活 (零依赖，+13 工具)
3. 自动记忆系统同步初始化

关键修复:
- Week 6 的 _init_mcp_client 是 async，在同步 __init__ 中永不执行
- Week 7 改为: 在 patched __init__ 中调用同步激活函数
- 确保 EnhancedSuXiao() 实例化后立即拥有 63 个命令

使用方法:
    from week7_enhancements.week7_patch import apply_week7_patch
    apply_week7_patch(EnhancedSuXiao, EnhancedYunisi)
"""

import sys
import traceback
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

HAS_WEEK7_MODULES = False
try:
    import mcp_autoconfig
    import concurrency_safety
    HAS_WEEK7_MODULES = True
except ImportError as e:
    print(f"⚠️  Week 7 模块加载失败: {e}")
    HAS_WEEK7_MODULES = False


def apply_week7_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    if not HAS_WEEK7_MODULES:
        print("❌ Week 7 模块不可用，跳过补丁")
        return False

    print("\n🔧 正在应用 Week 7 补丁...")

    # 1. 并发安全锁
    concurrency_safety.patch_persistent_session_manager()

    # 2. MCP 同步激活 + 记忆初始化（patch __init__）
    _patch_init_for_production(EnhancedSuXiao_class)
    _patch_init_for_production(EnhancedYunisi_class)

    print("✅ Week 7 补丁应用完成！")
    print("   - 持久化会话: threading.Lock 并发安全")
    print("   - MCP 客户端: 内置服务同步激活 (+13 工具)")
    print("   - 自动记忆: 同步初始化就绪")
    print("   - 生产就绪: 标记完成")
    return True


def _patch_init_for_production(agent_class):
    """
    在 agent __init__ 末尾同步激活 MCP 和记忆系统
    
    这是修复的核心：不再依赖 async _init_mcp_client，
    而是在 __init__ 阶段直接完成所有同步可完成的初始化。
    
    调用链:
      原始 __init__
        → Week 5 patched_init (+15 命令)
        → Week 6 patched_init (+7 命令)
        → Week 7 patched_init (本函数, +13 MCP + 记忆)
    """
    original_init = agent_class.__init__

    def production_init(self, *args, **kwargs):
        # 先执行之前的所有 __init__ (包括 Week 5/6 的 patched_init)
        original_init(self, *args, **kwargs)

        if not hasattr(self, 'command_system'):
            return

        # Week 7: 同步激活 MCP 内置服务
        try:
            count = mcp_autoconfig.activate_builtin_mcp_sync(self)
            if count > 0:
                pass  # activate_builtin_mcp_sync 内部已打印日志
        except Exception as e:
            print(f"  ⚠️  [{agent_class.__name__}] MCP 激活异常: {e}")

        # Week 7: 同步初始化记忆系统
        try:
            mcp_autoconfig.activate_auto_memory_sync(self)
        except Exception as e:
            print(f"  ⚠️  [{agent_class.__name__}] 记忆初始化异常: {e}")

    agent_class.__init__ = production_init
    print(f"  ✅ {agent_class.__name__}: __init__ 已增强 (MCP + 记忆同步激活)")


def test_week7_features():
    print("=" * 60)
    print(" Week 7 功能验证")
    print("=" * 60)

    base_path = '/home/qiu/Git -project/claw-x'
    for p in [base_path, f"{base_path}/claude_code/analysis", f"{base_path}/week6_enhancements"]:
        if p not in sys.path:
            sys.path.insert(0, p)

    print("\n1️⃣  测试并发安全:")
    try:
        concurrency_safety.test_concurrency_safety()
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        traceback.print_exc()

    print("\n2️⃣  测试 MCP 内置服务:")
    try:
        mcp_autoconfig.test_mcp_autoconfig()
    except Exception as e:
        print(f"  ❌ 失败: {e}")
        traceback.print_exc()

    print("\n3️⃣  测试完整集成 (Week 5 + 6 + 7):")
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi

        from week5_enhancements.week5_patch import apply_week5_patch
        apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)

        from week6_enhancements.week6_patch import apply_week6_patch
        apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)

        apply_week7_patch(EnhancedSuXiao, EnhancedYunisi)

        agent = EnhancedSuXiao()
        total = len(agent.command_system.commands)
        print(f"\n  📊 总命令数: {total} (目标 >= 63)")

        mcp_ok = hasattr(agent, '_mcp_adapter') and agent._mcp_adapter is not None
        mem_ok = hasattr(agent, '_auto_memory') and agent._auto_memory is not None
        print(f"  🔌 MCP: {'✅ 已激活' if mcp_ok else '❌ 未激活'}")
        print(f"  🧠 记忆: {'✅ 已就绪' if mem_ok else '❌ 未就绪'}")

        if total >= 63 and mcp_ok and mem_ok:
            print("\n  🎉 Week 7 集成验证通过!")
        else:
            print(f"\n  ⚠️  命令数 {total} < 63 或子系统未就绪")

    except Exception as e:
        print(f"  ❌ 集成测试失败: {e}")
        traceback.print_exc()

    print("\n" + "=" * 60)


if __name__ == "__main__":
    test_week7_features()
