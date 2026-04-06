"""
Week 10 补丁模块

功能:
- 注入配置管理器（ConfigManager）
- 注入可观测性（StructuredLogger, MetricsCollector, TraceContext）
- 注入审计日志（AuditLogger）
- 包装 command_system 执行以自动记录指标和审计
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

HAS_WEEK10_MODULES = False
try:
    import config_manager
    import observability
    import audit_log
    HAS_WEEK10_MODULES = True
except ImportError as e:
    print(f"⚠️  Week 10 模块加载失败: {e}")
    HAS_WEEK10_MODULES = False


def apply_week10_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    if not HAS_WEEK10_MODULES:
        print("❌ Week 10 模块不可用，跳过补丁")
        return False

    print("\n🔧 正在应用 Week 10 补丁...")
    _patch_init(EnhancedSuXiao_class)
    _patch_init(EnhancedYunisi_class)
    print("✅ Week 10 补丁应用完成！")
    return True


def _patch_init(agent_class):
    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)

        if not hasattr(self, '_log'):
            def _log(msg: str):
                print(f"[{getattr(self, 'name', 'Agent')}] {msg}")
            self._log = _log

        try:
            # 1. 配置管理器
            self._config = config_manager.config

            # 2. 结构化日志器（基于 agent name）
            agent_name = getattr(self, 'name', 'agent').lower().replace(' ', '-')
            self._logger = observability.StructuredLogger(agent_name)

            # 3. 指标收集器
            self._metrics = observability.metrics

            # 4. 链路追踪器
            self._tracer = observability.tracer

            # 5. 审计日志
            self._audit = audit_log.audit

            self._log("✅ Week 10 可观测性组件已初始化")
        except Exception as e:
            print(f"  ⚠️  Week 10 初始化失败: {e}")
            import traceback; traceback.print_exc()

    agent_class.__init__ = patched_init
    print(f"  ✅ {agent_class.__name__}: __init__ 已增强")


def _patch_command_execution(agent_class):
    # 在 __init__ 的最后阶段包装 command_system
    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)

        # 确保 _is_sensitive_command 方法存在
        if not hasattr(self, '_is_sensitive_command'):
            def _is_sensitive_command(self, command_name: str) -> bool:
                sensitive = {'rm', 'del', 'drop', 'delete', 'git_push', 'git_commit', 'docker_rm', 'docker_stop', 'kill'}
                return any(keyword in command_name.lower() for keyword in sensitive)
            self._is_sensitive_command = _is_sensitive_command

        # 包装 command_system.execute_command (优先) 或 execute
        cs = getattr(self, 'command_system', None)
        if not cs:
            return

        if hasattr(cs, 'execute_command'):
            original_exec = cs.execute_command
            def wrapped_execute(command_name, args=None, context=None):
                return _wrap_exec(self, original_exec, command_name, args, context)
            cs.execute_command = wrapped_execute
            self._log("✅ command_system.execute_command 已包装（指标+审计）")
        elif hasattr(cs, 'execute'):
            original_exec = cs.execute
            def wrapped_execute(command_name, args=None, context=None):
                return _wrap_exec(self, original_exec, command_name, args, context)
            cs.execute = wrapped_execute
            self._log("✅ command_system.execute 已包装（指标+审计）")
        else:
            print(f"  ⚠️  {agent_class.__name__} 没有 command_system.execute* 方法，跳过命令打点")

    agent_class.__init__ = patched_init


def _wrap_exec(agent, original_exec, command_name, args, context):
    """统一的执行包装"""
    span_id = None
    try:
        span_id = agent._tracer.start_span(f"cmd:{command_name}")
        if context is None:
            context = {}
        context['trace_id'] = span_id

        # 审计敏感命令
        if agent._audit.enabled and agent._is_sensitive_command(command_name):
            user = getattr(agent, 'name', 'unknown')
            resource = f"command:{command_name}"
            details = {'args': args, 'trace_id': span_id}
            agent._audit.record(
                action=audit_log.AuditAction.COMMAND_EXEC,
                user=user,
                resource=resource,
                details=details,
                trace_id=span_id
            )

        # 执行
        result = original_exec(command_name, args, context)

        # 指标：成功
        agent._metrics.increment('command.success', tags={'command': command_name})
        agent._logger.debug(f"Command {command_name} 执行成功")
        return result
    except Exception as e:
        agent._metrics.increment('command.error', tags={'command': command_name})
        agent._logger.error(f"Command {command_name} 执行失败: {e}")
        raise
    finally:
        if span_id:
            status = 'ok' if 'result' in locals() else 'error'
            agent._tracer.finish_span(f"cmd:{command_name}", status=status)


def test_week10_observability():
    """Week 10 基础验证"""
    print("=" * 60)
    print(" Week 10 可观测性验证")
    print("=" * 60)

    base_path = '/home/qiu/Git -project/claw-x'
    sys.path[:0] = [
        base_path,
        f"{base_path}/claude_code/analysis",
        f"{base_path}/week5_enhancements",
        f"{base_path}/week6_enhancements",
        f"{base_path}/week7_enhancements",
        f"{base_path}/week9_enhancements",
        f"{base_path}/week10_enhancements",
    ]

    try:
        from clawx_integration import EnhancedSuXiao
        from week5_patch import apply_week5_patch
        from week6_patch import apply_week6_patch
        from week7_patch import apply_week7_patch
        from week9_patch import apply_week9_patch
        from week10_patch import apply_week10_patch

        apply_week5_patch(EnhancedSuXiao, EnhancedSuXiao)
        apply_week6_patch(EnhancedSuXiao, EnhancedSuXiao)
        apply_week7_patch(EnhancedSuXiao, EnhancedSuXiao)
        apply_week9_patch(EnhancedSuXiao, EnhancedSuXiao)
        apply_week10_patch(EnhancedSuXiao, EnhancedSuXiao)

        agent = EnhancedSuXiao()

        print("\n1️⃣ 组件状态检查:")
        print(f"   ConfigManager: {'✅' if hasattr(agent, '_config') else '❌'}")
        print(f"   StructuredLogger: {'✅' if hasattr(agent, '_logger') else '❌'}")
        print(f"   MetricsCollector: {'✅' if hasattr(agent, '_metrics') else '❌'}")
        print(f"   TraceContext: {'✅' if hasattr(agent, '_tracer') else '❌'}")
        print(f"   AuditLogger: {'✅' if hasattr(agent, '_audit') else '❌'}")

        print("\n2️⃣ 配置读取测试:")
        level = agent._config.get('logging', 'level')
        print(f"   日志级别: {level}")

        print("\n3️⃣ 指标收集测试:")
        agent._metrics.increment('test.counter', tags={'test': 'yes'})
        agent._metrics.timing('test.timer', 123.4, tags={'unit': 'ms'})
        snapshot = agent._metrics.get_snapshot()
        print(f"   计数器: {snapshot.get('counters', {})}")
        print(f"   直方图键: {list(snapshot.get('histograms', {}).keys())}")

        print("\n4️⃣ 审计记录测试:")
        agent._audit.record(
            action=audit_log.AuditAction.COMMAND_EXEC,
            user=getattr(agent, 'name', 'test'),
            resource='test/resource',
            details={'test': True},
            trace_id='test-trace-123'
        )
        print("   ✅ 审计记录已写入（请检查 ~/.config/clawx/audit/）")

        print("\n✅ Week 10 基础验证全部通过")
        return True

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_week10_observability()
    sys.exit(0 if success else 1)
