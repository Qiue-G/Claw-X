"""
Week 20 补丁: 测试体系化

目标:
- 系统级测试：套件、工作流、环境隔离
- 性能基准测试：启动速度、命令响应、内存占用
- 端到端测试：完整对话流程验证

新命令:
- skill_suite     - 运行测试套件
- skill_workflow  - 运行多技能工作流
- skill_benchmark - 性能基准测试
- skill_e2e       - 端到端场景测试

依赖:
- skill_tester (Week 16)
"""

import sys


def apply_week20_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """应用 Week 20 补丁（类级增强，仅标记，实际注册走 instance patch）"""
    
    print("\n[11/11] 加载 Week 20 补丁（测试体系化）...")
    
    try:
        # 导入新模块（延迟导入避免循环）
        from enhancements.week20_testing.system_test_engine import (
            get_engine,
            skill_suite_command,
            skill_workflow_command
        )
        from enhancements.week20_testing.performance_benchmark import (
            get_benchmark,
            skill_benchmark_command
        )
        from enhancements.week20_testing.e2e_test_runner import (
            get_e2e_runner,
            skill_e2e_command
        )
        
        def patch_init(original_init):
            """增强 __init__：对新实例应用补丁（full 模式）"""
            def new_init(self, *args, **kwargs):
                result = original_init(self, *args, **kwargs)
                # Full 模式下实例刚创建，后续由 instance patch 注册命令
                return result
            return new_init
        
        # 1. 增强类 __init__（对新实例生效）
        if hasattr(EnhancedSuXiao_class, '__init__'):
            original_init = EnhancedSuXiao_class.__init__
            EnhancedSuXiao_class.__init__ = patch_init(original_init)
            print("  ✅ EnhancedSuXiao: test system class patch installed")
        
        if hasattr(EnhancedYunisi_class, '__init__'):
            original_init = EnhancedYunisi_class.__init__
            EnhancedYunisi_class.__init__ = patch_init(original_init)
            print("  ✅ EnhancedYunisi: test system class patch installed")
        
        # 2. 注册 instance patch 函数供 PatchRegistry 调用
        def apply_week20_patch_to_instance(instance):
            """对已存在的 agent 实例注册 Week 20 命令（lazy/full 模式）"""
            try:
                instance.command_system.register_command(
                    name='skill_suite',
                    handler=skill_suite_command,
                    description='运行测试套件（分组管理多个测试）',
                    examples=['/skill_suite --list', '/skill_suite --run full_integration']
                )
                instance.command_system.register_command(
                    name='skill_workflow',
                    handler=skill_workflow_command,
                    description='运行多技能工作流（带变量传递和断言）',
                    examples=['/skill_workflow --list', '/skill_workflow deploy_pipeline branch=main']
                )
                instance.command_system.register_command(
                    name='skill_benchmark',
                    handler=skill_benchmark_command,
                    description='性能基准测试（启动速度、命令响应、内存）',
                    examples=['/skill_benchmark start-time', '/skill_benchmark command git_status', '/skill_benchmark full']
                )
                instance.command_system.register_command(
                    name='skill_e2e',
                    handler=skill_e2e_command,
                    description='端到端场景测试（模拟完整用户对话）',
                    examples=['/skill_e2e --list', '/skill_e2e simple_chat']
                )
                
                print(f"[Week20] ✅ 已为 {instance.name} 注册 4 个测试体系化命令（instance patch）")
                
                # 初始化引擎（懒惰加载）
                try:
                    engine = get_engine()
                    benchmark = get_benchmark()
                    e2e_runner = get_e2e_runner()
                    print(f"[Week20] ✅ 测试引擎已就绪")
                except Exception as e:
                    print(f"[Week20] ⚠️  测试引擎初始化失败: {e}")
            except Exception as e:
                print(f"[Week20] ⚠️  实例补丁失败: {e}")
                import traceback
                traceback.print_exc()
        
        # 挂载到模块全局
        globals()['apply_week20_patch_to_instance'] = apply_week20_patch_to_instance
        
        print("✅ Week 20 补丁应用完成！")
        return True
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"❌ Week 20 补丁加载失败: {e}")
        return False
