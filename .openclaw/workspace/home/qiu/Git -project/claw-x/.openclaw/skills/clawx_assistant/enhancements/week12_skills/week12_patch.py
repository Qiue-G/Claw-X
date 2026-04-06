"""---
---
name: week12_patch
version: "1.0.0"
description: week12_patch 技能
author: ClawX Team
tags: ["week12_patch"]
commands: ["week12_patch"]
---
"""

# -*- coding: utf-8 -*-
"""
Week 12: 核心技能补丁
功能：
  - skillify: 导出会话为技能包
  - verify: 验证任务完成度
  - updateConfig: 动态更新配置

注意：此补丁在 __init__ 中应用（实例级别），而非类级别
"""

from typing import Any


def apply_week12_patch_to_instance(instance: Any) -> dict:
    """
    应用 Week 12 补丁到实例
    
    Args:
        instance: Agent 实例（EnhancedSuXiao 或 EnhancedYunisi）
        
    Returns:
        补丁应用结果
    """
    results = {
        'success': True,
        'skills': {},
        'commands_added': 0
    }
    
    # 1. 应用 skillify 补丁
    try:
        from enhancements.week12_skills.skillify_tool import skillify_command
        
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'skillify',
                skillify_command,
                description='导出会话为技能包',
                examples=[
                    'skillify --mode full',
                    'skillify --mode lite',
                    'skillify --session <session_id>'
                ]
            )
            print("  ✅ skillify 命令已注册")
            results['skills']['skillify'] = {
                'status': 'success',
                'description': '导出会话为技能包',
                'modes': ['full', 'lite']
            }
            results['commands_added'] += 1
        else:
            raise Exception("command_system 不存在")
    
    except Exception as e:
        print(f"  ❌ skillify 命令注册失败：{e}")
        results['skills']['skillify'] = {
            'status': 'failed',
            'error': str(e)
        }
        results['success'] = False
    
    # 2. 应用 verify 补丁
    try:
        from enhancements.week12_skills.verify_command import verify_task_command
        
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'verify_task',
                verify_task_command,
                description='验证任务完成度',
                examples=[
                    'verify_task --mode auto',
                    'verify_task --mode manual --context {...}',
                    'verify_task --checks quality,security'
                ]
            )
            print("  ✅ verify_task 命令已注册")
            results['skills']['verify'] = {
                'status': 'success',
                'description': '验证任务完成度',
                'modes': ['auto', 'manual']
            }
            results['commands_added'] += 1
        else:
            raise Exception("command_system 不存在")
    
    except Exception as e:
        print(f"  ❌ verify_task 命令注册失败：{e}")
        results['skills']['verify'] = {
            'status': 'failed',
            'error': str(e)
        }
        results['success'] = False
    
    # 3. 应用 updateConfig 补丁
    try:
        from enhancements.week12_skills.config_updater import update_config_command
        
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'update_config',
                update_config_command,
                description='动态更新配置',
                examples=[
                    'update_config --key "system.log_level" --value "DEBUG"',
                    'update_config --file config.yaml',
                    'update_config --scope runtime',
                    'update_config --show',
                    'update_config --key "system.log_level" --dry-run'
                ]
            )
            print("  ✅ update_config 命令已注册")
            results['skills']['updateConfig'] = {
                'status': 'success',
                'description': '动态更新配置',
                'scopes': ['runtime', 'persistent']
            }
            results['commands_added'] += 1
        else:
            raise Exception("command_system 不存在")
    
    except Exception as e:
        print(f"  ❌ update_config 命令注册失败：{e}")
        results['skills']['updateConfig'] = {
            'status': 'failed',
            'error': str(e)
        }
        results['success'] = False
    
    return results


def apply_week12_patch(EnhancedSuXiao_class, EnhancedYunisi_class) -> dict:
    """
    应用 Week 12 补丁（兼容接口，实际在实例初始化时应用）
    
    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类
        EnhancedYunisi_class: EnhancedYunisi 类
        
    Returns:
        补丁应用结果
    """
    print("\n" + "="*60)
    print(" 应用 Week 12 补丁")
    print(" 核心技能：skillify + verify + updateConfig")
    print(" 注意：实际注册将在 __init__ 中进行")
    print("="*60)
    
    # 保存补丁应用到 __init__ 的钩子
    # 实际注册会在 EnhancedSuXiao.__init__ 和 EnhancedYunisi.__init__ 中调用 apply_week12_patch_to_instance
    
    # 增强 __init__ 方法
    original_suxiao_init = EnhancedSuXiao_class.__init__
    original_yunisi_init = EnhancedYunisi_class.__init__
    
    def enhanced_suxiao_init(self, *args, **kwargs):
        original_suxiao_init(self, *args, **kwargs)
        # 在 __init__ 完成后应用 Week 12 补丁
        print("\n[苏晓] 应用 Week 12 补丁...")
        results = apply_week12_patch_to_instance(self)
        if results['success']:
            print(f"[苏晓] ✅ Week 12 补丁应用完成 (+{results['commands_added']} 个命令)")
    
    def enhanced_yunisi_init(self, *args, **kwargs):
        original_yunisi_init(self, *args, **kwargs)
        # 在 __init__ 完成后应用 Week 12 补丁
        print("\n[尤妮丝] 应用 Week 12 补丁...")
        results = apply_week12_patch_to_instance(self)
        if results['success']:
            print(f"[尤妮丝] ✅ Week 12 补丁应用完成 (+{results['commands_added']} 个命令)")
    
    # 替换 __init__ 方法
    EnhancedSuXiao_class.__init__ = enhanced_suxiao_init
    EnhancedYunisi_class.__init__ = enhanced_yunisi_init
    
    print("\n" + "="*60)
    print(" Week 12 补丁钩子已安装")
    print(" 将在实例化时注册以下命令:")
    print("    📦 skillify - 导出会话为技能包")
    print("    ✅ verify_task - 验证任务完成度")
    print("    ⚙️  update_config - 动态更新配置")
    print("="*60 + "\n")
    
    return {
        'success': True,
        'message': 'Week 12 补丁钩子已安装，将在实例化时应用',
        'commands_to_add': ['skillify', 'verify_task', 'update_config']
    }


# 模块级导出
__all__ = ['apply_week12_patch', 'apply_week12_patch_to_instance']
