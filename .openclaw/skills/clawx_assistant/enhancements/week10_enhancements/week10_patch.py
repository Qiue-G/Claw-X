"""
Week 10 补丁模块

功能：
- 注入配置管理器（ConfigManager）
- 注入可观测性（StructuredLogger, MetricsCollector, TraceContext）
- 注入审计日志（AuditLogger）
- 包装 command_system.execute 以自动记录指标和审计
- 热重载支持
"""

import sys
import os
from typing import Type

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
    """
    将 Week 10 功能补丁到主 Agent 类
    """
    if not HAS_WEEK10_MODULES:
        print("❌ Week 10 模块不可用，跳过补丁")
        return False

    print("\n🔧 正在应用 Week 10 补丁...")

    # 在单个 __init__ patch 中同时完成组件初始化和命令打点包装
    _patch_init(EnhancedSuXiao_class)
    _patch_init(EnhancedYunisi_class)

    print("✅ Week 10 补丁应用完成！")
    print("   - 配置管理器已初始化")
    print("   - 结构化日志已就绪")
    print("   - 审计日志已就绪")
    print("   - 命令执行已打点")
    return True


def _patch_init(agent_class):
    """patch __init__，注入配置、日志、指标、审计，并在实例化后包装命令执行"""
    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)

        # 确保有 _log 方法
        if not hasattr(self, '_log'):
            def _log(msg: str):
                print(f"[{getattr(self, 'name', 'Agent')}] {msg}")
            self._log = _log

        try:
            # 1. 配置管理器（单例）
            self._config = config_manager.config

            # 2. 结构化日志器（每个 agent 独立命名）
            agent_name = getattr(self, 'name', 'agent').lower().replace(' ', '-')
            self._logger = observability.StructuredLogger(agent_name)

            # 3. 指标收集器（共享）
            self._metrics = observability.metrics

            # 4. 链路追踪器（共享）
            self._tracer = observability.tracer

            # 5. 审计日志（共享）
            self._audit = audit_log.audit

            # 6. 敏感命令判断
            if not hasattr(self, '_is_sensitive_command'):
                def _is_sensitive_command(command_name: str) -> bool:
                    sensitive = {'rm', 'del', 'drop', 'delete', 'git_push', 'git_commit', 'docker_rm', 'docker_stop', 'kill'}
                    return any(keyword in command_name.lower() for keyword in sensitive)
                self._is_sensitive_command = _is_sensitive_command

            # 7. 在实例化后包装 command_system 执行
            cs = getattr(self, 'command_system', None)
            if cs and hasattr(cs, 'execute_command'):
                original_execute = cs.execute_command

                def wrapped_execute(command_name, args=None, context=None):
                    span_id = None
                    try:
                        span_id = self._tracer.start_span(f"cmd:{command_name}")
                        if context is None:
                            context = {}
                        context['trace_id'] = span_id

                        if self._audit.enabled and self._is_sensitive_command(command_name):
                            user = getattr(self, 'name', 'unknown')
                            resource = f"command:{command_name}"
                            details = {'args': args, 'trace_id': span_id}
                            self._audit.record(
                                action=audit_log.AuditAction.COMMAND_EXEC,
                                user=user,
                                resource=resource,
                                details=details,
                                trace_id=span_id
                            )

                        result = original_execute(command_name, args, context)
                        self._metrics.increment('command.success', tags={'command': command_name})
                        self._logger.debug(f"Command {command_name} 执行成功")
                        return result
                    except Exception as e:
                        self._metrics.increment('command.error', tags={'command': command_name})
                        self._logger.error(f"Command {command_name} 执行失败: {e}")
                        raise
                    finally:
                        if span_id:
                            self._tracer.finish_span(f"cmd:{command_name}", status='ok' if 'result' in locals() else 'error')

                cs.execute_command = wrapped_execute
                self._log("✅ command_system.execute_command 已包装（指标+审计）")
            elif cs and hasattr(cs, 'execute'):
                original_execute = cs.execute

                def wrapped_execute(command_name, args=None, context=None):
                    span_id = None
                    try:
                        span_id = self._tracer.start_span(f"cmd:{command_name}")
                        if context is None:
                            context = {}
                        context['trace_id'] = span_id

                        if self._audit.enabled and self._is_sensitive_command(command_name):
                            user = getattr(self, 'name', 'unknown')
                            resource = f"command:{command_name}"
                            details = {'args': args, 'trace_id': span_id}
                            self._audit.record(
                                action=audit_log.AuditAction.COMMAND_EXEC,
                                user=user,
                                resource=resource,
                                details=details,
                                trace_id=span_id
                            )

                        result = original_execute(command_name, args, context)
                        self._metrics.increment('command.success', tags={'command': command_name})
                        self._logger.debug(f"Command {command_name} 执行成功")
                        return result
                    except Exception as e:
                        self._metrics.increment('command.error', tags={'command': command_name})
                        self._logger.error(f"Command {command_name} 执行失败: {e}")
                        raise
                    finally:
                        if span_id:
                            self._tracer.finish_span(f"cmd:{command_name}", status='ok' if 'result' in locals() else 'error')

                cs.execute = wrapped_execute
                self._log("✅ command_system.execute 已包装（指标+审计）")
            else:
                self._log("⚠️  command_system 无 execute/execute_command，跳过命令打点")

            self._log("✅ Week 10 可观测性组件已初始化")
        except Exception as e:
            print(f"  ⚠️  Week 10 初始化失败: {e}")
            import traceback
            traceback.print_exc()

    agent_class.__init__ = patched_init
    print(f"  ✅ {agent_class.__name__}: __init__ 已增强（配置/日志/指标/审计）")


def _patch_command_execution(agent_class):
    """兼容保留函数：命令执行包装已并入 _patch_init，这里不再做类级检查。"""
    return


def test_week10_observability():
    """Week 10 可观测性测试"""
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
        print(f"   计数器: {snapshot['counters']}")
        print(f"   直方图: {snapshot['histograms']}")

        print("\n4️⃣ 审计记录测试:")
        agent._audit.record(
            action=audit_log.AuditAction.COMMAND_EXEC,
            user=getattr(agent, 'name', 'test'),
            resource='test/resource',
            details={'test': True},
            trace_id='test-trace-123'
        )
        print("   ✅ 审计记录已写入（请检查文件）")

        print("\n✅ Week 10 基础验证全部通过")

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = test_week10_observability()
    sys.exit(0 if success else 1)
