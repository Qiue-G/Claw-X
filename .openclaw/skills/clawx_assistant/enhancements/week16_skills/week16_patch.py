"""
Week 16 补丁加载器

职责:
- 注册 Week 16 新增的依赖管理和组合系统命令
- 初始化 DependencyManager 和 SkillComposer 并注入到 agent

命令列表:
- /skill_deps - 显示技能依赖图
- /skill_check - 验证依赖完整性
- /compose - 创建或执行组合技能
- /pipeline - 执行或管理流水线
- /skill_test - 运行技能测试（YAML 定义 + 断言）
"""

import sys
import os


def apply_week16_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """应用 Week 16 补丁"""
    
    print("\n[10/10] 加载 Week 16 补丁...")
    
    try:
        # 导入依赖管理模块
        from enhancements.week16_skills.skill_dependencies import (
            DependencyManager,
            set_dependency_manager,
            skill_deps_command,
            skill_check_command
        )
        from enhancements.week16_skills.skill_composer import (
            SkillComposer,
            compose_command,
            pipeline_command
        )
        from enhancements.week16_skills.skill_tester import (
            get_tester,
            skill_test_command
        )
        
        def patch_init(original_init):
            """增强 __init__：初始化依赖管理器 + 组合器 + 测试器"""
            def new_init(self, *args, **kwargs):
                # 调用原始 init
                result = original_init(self, *args, **kwargs)
                
                # 1. 注入依赖管理器
                if hasattr(self, '_skill_registry'):
                    manager = DependencyManager()
                    manager.load_from_registry()
                    set_dependency_manager(manager)
                    
                    # 注册依赖管理命令
                    self.command_system.register_command(
                        name='skill_deps',
                        handler=skill_deps_command,
                        description='显示技能依赖图（依赖分析、拓扑排序）',
                        examples=['/skill_deps', '/skill_deps git_remote_manage']
                    )
                    
                    self.command_system.register_command(
                        name='skill_check',
                        handler=skill_check_command,
                        description='验证所有技能依赖完整性',
                        examples=['/skill_check']
                    )
                    
                    print(f"[Week16] ✅ 已注册 2 个依赖管理命令")
                    print(f"[Week16] 依赖管理器已初始化（技能数: {len(manager.nodes)}）")
                else:
                    print("[Week16] ⚠️  _skill_registry 不存在，跳过依赖管理器初始化")
                
                # 2. 注入组合器
                composer = SkillComposer(self.command_system)
                # 注册组合命令
                self.command_system.register_command(
                    name='compose',
                    handler=compose_command,
                    description='创建或执行组合技能（多个技能串联）',
                    examples=['/compose deploy = git_merge + docker_build', '/compose list']
                )
                self.command_system.register_command(
                    name='pipeline',
                    handler=pipeline_command,
                    description='执行或管理流水线',
                    examples=['/pipeline ci', '/pipeline deploy --branch main']
                )
                
                # 将组合器挂载到 agent 实例
                self._skill_composer = composer
                
                print(f"[Week16] ✅ 已注册 2 个组合系统命令")
                
                # 3. 注入测试器（覆盖率集成）
                tester = get_tester()
                # 将 command_system 注入 tester 以便执行命令
                tester._command_system = self.command_system
                # 注册测试命令
                self.command_system.register_command(
                    name='skill_test',
                    handler=skill_test_command,
                    description='运行技能测试（YAML 定义 + 断言）',
                    examples=[
                        '/skill_test tests/git_merge_test.yaml',
                        '/skill_test --dir tests/',
                        '/skill_test --coverage'
                    ]
                )
                
                # 启用覆盖率统计（测试模式下）
                tester.set_coverage_enabled(True)
                
                print(f"[Week16] ✅ 已注册 1 个测试框架命令")
                
                return result
            return new_init
        
        # 应用增强
        EnhancedSuXiao_class._original_init = EnhancedSuXiao_class.__init__
        EnhancedYunisi_class._original_init = EnhancedYunisi_class.__init__
        
        EnhancedSuXiao_class.__init__ = patch_init(EnhancedSuXiao_class._original_init)
        EnhancedYunisi_class.__init__ = patch_init(EnhancedYunisi_class._original_init)
        
        print("  ✅ Week 16 patch applied (+3 个命令)")
        return True
        
    except Exception as e:
        print(f"  ❌ Week 16 patch failed: {e}")
        import traceback
        traceback.print_exc()
        return False
