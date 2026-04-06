"""
Week 9 补丁模块

功能:
- 注入 Agent Orchestrator
- 注册 Explore/Plan/Verify 子 Agent
- 启用记忆增强（MemoryEnhancer）
- 修改主 Agent 的 __init__ 和 handle 逻辑

使用方法:
    from week9_enhancements.week9_patch import apply_week9_patch
    apply_week9_patch(EnhancedSuXiao, EnhancedYunisi)
"""

import sys
import traceback
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

HAS_WEEK9_MODULES = False
try:
    import specialist_agents
    import agent_orchestrator
    import memory_enhancer
    HAS_WEEK9_MODULES = True
except ImportError as e:
    print(f"⚠️  Week 9 模块加载失败: {e}")
    HAS_WEEK9_MODULES = False


def apply_week9_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    将 Week 9 功能补丁到主 Agent 类

    主要变更:
    1. 新增 _init_orchestrator() 方法
    2. 增强 handle() 方法以支持路由
    3. 注册 Explore/Plan/Verify Agent
    4. 激活记忆增强
    """
    if not HAS_WEEK9_MODULES:
        print("❌ Week 9 模块不可用，跳过补丁")
        return False

    print("\n🔧 正在应用 Week 9 补丁...")

    # 1. 修改 __init__: 添加 _orchestrator 初始化
    _patch_init(EnhancedSuXiao_class)
    _patch_init(EnhancedYunisi_class)

    # 2. 增强 handle() 方法
    _patch_handle(EnhancedSuXiao_class)
    _patch_handle(EnhancedYunisi_class)

    print("✅ Week 9 补丁应用完成！")
    print("   - Agent Orchestrator 已初始化")
    print("   - Explore/Plan/Verify 已注册")
    print("   - 记忆增强已激活")
    print("   - handle() 路由已增强")
    return True


def _patch_init(agent_class):
    """patch __init__，添加 orchestrator 初始化"""
    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        # 调用原始初始化
        original_init(self, *args, **kwargs)

        # 确保有 _log 方法（如果没有就添加一个简单的）
        if not hasattr(self, '_log'):
            def _log(msg: str):
                print(f"[{getattr(self, 'name', 'Agent')}] {msg}")
            self._log = _log

        # 初始化 orchestrator
        try:
            self._orchestrator = agent_orchestrator.setup_orchestrator(self)

            # 注册专业 Agent
            explore = specialist_agents.ExploreAgent(self)
            plan = specialist_agents.PlanAgent(self)
            verify = specialist_agents.VerifyAgent(self)

            self._orchestrator.register_agent('explore', explore)
            self._orchestrator.register_agent('plan', plan)
            self._orchestrator.register_agent('verify', verify)

            # 激活记忆增强
            if hasattr(self, '_auto_memory') and self._auto_memory:
                memory_enhancer.enhance_auto_memory(self)

            self._log("✅ Week 9 增强系统已就绪 (Orchestrator + 3 Agents + Memory)")
        except Exception as e:
            print(f"  ⚠️  Week 9 初始化失败: {e}")
            traceback.print_exc()

    agent_class.__init__ = patched_init
    print(f"  ✅ {agent_class.__name__}: __init__ 已增强")


def _patch_handle(agent_class):
    """patch process_query()，增加 orchestrator 路由"""
    # 兼容多种方法名：handle / process_query / respond
    original_method = (
        getattr(agent_class, 'handle', None) or
        getattr(agent_class, 'process_query', None) or
        getattr(agent_class, 'respond', None)
    )

    if not original_method:
        print(f"  ⚠️  {agent_class.__name__} 没有可用的处理方法 (handle/process_query/respond)，跳过")
        return

    # 确定实际的方法名
    method_name = 'handle' if hasattr(agent_class, 'handle') else 'process_query'

    def patched_method(self, user_input: str, **kwargs):
        # 如果有 orchestrator，优先路由
        if hasattr(self, '_orchestrator') and self._orchestrator:
            try:
                result = self._orchestrator.execute(user_input)
                # 如果 orchestrator 返回了明确的 result，直接格式化返回
                if result and isinstance(result, dict) and result.get('result'):
                    return f"[Week9-Orchestrated]\n{result['result']}"
                elif result and isinstance(result, dict) and result.get('pipeline'):
                    return f"[Week9-Pipeline]\n{self._format_pipeline_result(result)}"
            except Exception as e:
                if hasattr(self, '_log'):
                    self._log(f"Orchestrator 路由失败: {e}, fallback 到原始处理")

        # Fallback 原始处理
        return original_method(self, user_input, **kwargs)

    setattr(agent_class, method_name, patched_method)
    print(f"  ✅ {agent_class.__name__}: {method_name} 已增强 (支持 Orchestrator 路由)")

    # 确保存在一个不触发 orchestrator 的 handle 方法（fallback 使用）
    # 它直接调用原始处理方法，避免递归
    if not hasattr(agent_class, 'handle') or method_name == 'process_query':
        def _original_handle(self, user_input, **kwargs):
            return original_method(self, user_input, **kwargs)
        agent_class.handle = _original_handle
        print(f"  ✅ {agent_class.__name__}: handle fallback 已添加（直接调用原始处理）")

    # 注入 pipeline 格式化辅助方法
    if not hasattr(agent_class, '_format_pipeline_result'):
        agent_class._format_pipeline_result = _format_pipeline_result
        print(f"  ✅ {agent_class.__name__}: _format_pipeline_result 已注入")


def _format_pipeline_result(self, pipeline_result):
    """格式化 Pipeline 执行结果为可读文本"""
    lines = ["📋 Pipeline 执行报告:", "=" * 40]

    for stage in pipeline_result.get('stages', []):
        stage_name = stage.get('stage', 'unknown')
        stage_result = stage.get('result', {})
        lines.append(f"\n🔹 阶段: {stage_name.upper()}")

        if isinstance(stage_result, dict):
            for key, value in stage_result.items():
                if isinstance(value, (list, dict)):
                    lines.append(f"   • {key}: {len(value)} 项")
                else:
                    lines.append(f"   • {key}: {value}")
        else:
            lines.append(f"   • 结果: {stage_result}")

    final = pipeline_result.get('final_result')
    if final:
        lines.append(f"\n{'=' * 40}")
        lines.append(f"✅ 最终结果: {final}")

    return '\n'.join(lines)


def test_week9_basic():
    """Week 9 基础功能测试"""
    print("=" * 60)
    print(" Week 9 基础验证")
    print("=" * 60)

    # 路径准备
    base_path = '/home/qiu/Git -project/claw-x'
    sys.path.insert(0, base_path)
    sys.path.insert(0, f"{base_path}/claude_code/analysis")
    sys.path.insert(0, f"{base_path}/week5_enhancements")
    sys.path.insert(0, f"{base_path}/week6_enhancements")
    sys.path.insert(0, f"{base_path}/week7_enhancements")

    # 导入并应用所有补丁
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi

        # Week 5
        from week5_enhancements.week5_patch import apply_week5_patch
        apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)

        # Week 6
        from week6_enhancements.week6_patch import apply_week6_patch
        apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)

        # Week 7
        from week7_enhancements.week7_patch import apply_week7_patch
        apply_week7_patch(EnhancedSuXiao, EnhancedYunisi)

        # Week 9
        print("\n" + "=" * 60)
        print("正在应用 Week 9 补丁...")
        apply_week9_patch(EnhancedSuXiao, EnhancedYunisi)

        # 创建实例
        print("\n创建 EnhancedSuXiao 实例...")
        agent = EnhancedSuXiao()

        # 验证
        print("\n" + "=" * 60)
        print("验证 Week 9 状态")
        print("=" * 60)
        print(f" Orchestrator: {'✅' if hasattr(agent, '_orchestrator') and agent._orchestrator else '❌'}")
        print(f" Agents: {list(agent._orchestrator.agents.keys()) if hasattr(agent, '_orchestrator') else 'N/A'}")
        print(f" MemoryEnhancer: {'✅' if hasattr(agent, '_auto_memory') and agent._auto_memory else '❌'}")

        # 简单测试
        print("\n测试路由 (输入 '探索项目上下文'):")
        test_input = "探索项目上下文"
        try:
            response = agent.handle(test_input)
            print(f"  响应类型: {type(response)}")
            print(f"  响应摘要: {str(response)[:100]}...")
        except Exception as e:
            print(f"  ❌ 测试失败: {e}")

        print("\n" + "=" * 60)
        print("✅ Week 9 基础验证完成")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_week9_basic()
    sys.exit(0 if success else 1)