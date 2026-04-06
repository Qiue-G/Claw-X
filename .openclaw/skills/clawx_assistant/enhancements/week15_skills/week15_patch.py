"""
Week 15 补丁加载器

职责:
- 注册 Week 15 新增的 7 个命令到 EnhancedSuXiao/Yunisi
- 命令列表: git_remote_manage, git_branch_manage, http_client, websocket_test, process_monitor_adv, disk_analyze, config_validate

注意: 使用增强 __init__ 模式，在实例化时激活
"""

import sys
import os
import traceback
from typing import Type, Any

def apply_week15_patch_to_instance(instance):
    """向实例注册 Week 15 命令"""
    results = {
        'success': True,
        'commands_added': 0,
        'skills': {}
    }
    
    if not hasattr(instance, 'command_system'):
        print("[Week15] ⚠️  command_system 不存在，跳过注册")
        return results
    
    # 7 个 P0 命令
    week15_skills = [
        ('git_remote_manage', 'Git 远程仓库管理'),
        ('git_branch_manage', 'Git 分支管理'),
        ('http_client', 'HTTP 请求工具'),
        ('websocket_test', 'WebSocket 测试'),
        ('process_monitor_adv', '高级进程监控'),
        ('disk_analyze', '磁盘分析（大文件 + 重复检测）'),
        ('config_validate', '配置文件验证（YAML/JSON）'),
    ]
    
    for skill_name, description in week15_skills:
        try:
            # 动态导入
            module = __import__(f'enhancements.week15_skills.{skill_name}', fromlist=[skill_name])
            handler = getattr(module, f'{skill_name}_command')
            
            # 注册
            instance.command_system.register_command(
                name=skill_name,
                handler=handler,
                description=description,
                examples=[f'/{skill_name} --help']
            )
            
            results['commands_added'] += 1
            print(f"[Week15] ✅ 命令已注册: {skill_name}")
            
        except Exception as e:
            print(f"[Week15] ⚠️  命令 {skill_name} 注册失败: {e}")
            traceback.print_exc()
            results['skills'][skill_name] = {'status': 'failed', 'error': str(e)}
    
    if results['commands_added'] > 0:
        results['skills']['week15'] = {'status': 'success', 'count': results['commands_added']}
        print(f"[Week15] ✅ 补丁完成（+{results['commands_added']} 个命令）")
    else:
        results['success'] = False
    
    return results


def apply_week15_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    Week 15 补丁入口
    
    增强两个 Agent 类的 __init__，在实例化时自动注册 Week 15 命令
    """
    print("\n" + "=" * 60)
    print("Week 15 补丁加载（核心功能补充）")
    print("=" * 60)
    
    original_suxiao_init = EnhancedSuXiao_class.__init__
    original_yunisi_init = EnhancedYunisi_class.__init__
    
    def enhanced_suxiao_init(self, *args, **kwargs):
        original_suxiao_init(self, *args, **kwargs)
        if hasattr(self, 'command_system'):
            print("[苏晓] 应用 Week 15 补丁...")
            results = apply_week15_patch_to_instance(self)
            if results['commands_added'] > 0:
                print(f"[苏晓] ✅ Week 15: +{results['commands_added']} 个命令")
        else:
            print("[苏晓] ⚠️  command_system 不存在，跳过 Week 15")
    
    def enhanced_yunisi_init(self, *args, **kwargs):
        original_yunisi_init(self, *args, **kwargs)
        if hasattr(self, 'command_system'):
            print("[尤妮丝] 应用 Week 15 补丁...")
            results = apply_week15_patch_to_instance(self)
            if results['commands_added'] > 0:
                print(f"[尤妮丝] ✅ Week 15: +{results['commands_added']} 个命令")
        else:
            print("[尤妮丝] ⚠️  command_system 不存在，跳过 Week 15")
    
    # 替换 __init__
    EnhancedSuXiao_class.__init__ = enhanced_suxiao_init
    EnhancedYunisi_class.__init__ = enhanced_yunisi_init
    
    print("✅ Week 15 补丁钩子已安装（将在实例化时注册命令）")
