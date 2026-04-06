"""
Week 13 补丁加载器

加载所有 Week 13 的补丁（实例级注册）:
- debug_enhanced: 系统诊断
- batch_execute: 批量执行
- code_review: 代码审查
- quick_fix: 快速修复
- remember: 记忆审查
- memory_search: 记忆搜索
- memory_cleanup: 记忆清理
- web_scraper: 网页抓取 (Part C)
- stuck_helper: 卡住求助 (Part C)
- simplify: 简化任务 (Part C)

注意：使用增强 __init__ 模式，在实例化时注册命令
"""

from typing import Type, Any


def apply_week13_patch_to_instance(instance: Any) -> dict:
    """
    应用 Week 13 补丁到实例

    Args:
        instance: Agent 实例（EnhancedSuXiao 或 EnhancedYunisi）

    Returns:
        补丁应用结果
    """
    print(f"  [apply_week13_patch_to_instance] 开始执行，instance type: {type(instance)}")
    results = {
        'success': True,
        'skills': {},
        'commands_added': 0
    }

    # 1. debug_enhanced
    try:
        from .debug_enhanced import debug_enhanced_command
        print(f"  [DEBUG] 导入 debug_enhanced_command: {debug_enhanced_command}")
        if hasattr(instance, 'command_system'):
            print(f"  [DEBUG] instance.command_system 存在，类型: {type(instance.command_system)}")
            instance.command_system.register_command(
                'debug_enhanced',
                debug_enhanced_command,
                description='系统诊断工具（集成 ps/top/env）\n\n用法: /debug_enhanced --auto  # 自动诊断',
                examples=[
                    '/debug_enhanced --auto',
                    '/debug_enhanced --system',
                    '/debug_enhanced --error "Permission denied"'
                ]
            )
            print(f"  [DEBUG] debug_enhanced 已调用 register_command")
            results['commands_added'] += 1
            results['skills']['debug_enhanced'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        print(f"  [DEBUG] debug_enhanced 异常: {type(e).__name__}: {e}")
        results['skills']['debug_enhanced'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 2. batch_execute
    try:
        from .batch_execute import batch_run_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'batch_run',
                batch_run_command,
                description='批量执行多个命令\n\n用法: /batch_run --commands "cmd1; cmd2"',
                examples=[
                    '/batch_run --commands "ls -la; pwd; whoami"',
                    '/batch_run --file commands.txt --parallel'
                ]
            )
            results['commands_added'] += 1
            results['skills']['batch_execute'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['batch_execute'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 3. code_review
    try:
        from .code_review import code_review_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'code_review',
                code_review_command,
                description='代码审查工具（质量 + 安全 + 风格 + 性能）\n\n用法: /code_review --file <path> --all',
                examples=[
                    '/code_review --file src/main.py',
                    '/code_review --file src/main.py --security'
                ]
            )
            results['commands_added'] += 1
            results['skills']['code_review'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['code_review'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 4. quick_fix
    try:
        from .quick_fix import quick_fix_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'quick_fix',
                quick_fix_command,
                description='快速修复常见错误\n\n用法: /quick_fix --error "<error message>"',
                examples=[
                    '/quick_fix --error "SyntaxError: invalid syntax"',
                    '/quick_fix --error "KeyError: \'name\'"'
                ]
            )
            results['commands_added'] += 1
            results['skills']['quick_fix'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['quick_fix'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 5. remember (记忆审查)
    try:
        from .remember import memory_review_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'memory_review',
                memory_review_command,
                description='记忆审查工具\n\n用法: /memory_review --all | --recent <n> | --category <cat> | --min-score <float>',
                examples=[
                    '/memory_review --all',
                    '/memory_review --recent 10',
                    '/memory_review --category "work"',
                    '/memory_review --min-score 0.8'
                ]
            )
            results['commands_added'] += 1
            results['skills']['remember'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['remember'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 6. memory_search
    try:
        from .memory_search import memory_search_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'memory_search',
                memory_search_command,
                description='记忆搜索工具（关键词/时间范围/语义）\n\n用法: /memory_search --query "关键词" | --semantic "描述" | --after/--before <date>',
                examples=[
                    '/memory_search --query "会议"',
                    '/memory_search --semantic "上周的讨论"',
                    '/memory_search --after "2026-04-01" --limit 20'
                ]
            )
            results['commands_added'] += 1
            results['skills']['memory_search'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['memory_search'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 7. memory_cleanup
    try:
        from .memory_cleanup import memory_cleanup_command

        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'memory_cleanup',
                memory_cleanup_command,
                description='记忆清理工具（过期/相似/低重要性）\n\n用法: /memory_cleanup --dry-run | --expire-days <n> | --merge-similar | --min-score <float>',
                examples=[
                    '/memory_cleanup --dry-run',
                    '/memory_cleanup --expire-days 30 --confirm',
                    '/memory_cleanup --merge-similar --confirm',
                    '/memory_cleanup --min-score 0.3 --confirm'
                ]
            )
            results['commands_added'] += 1
            results['skills']['memory_cleanup'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['memory_cleanup'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 8. web_scraper (Part C - 待实现)
    try:
        from .web_scraper import web_scraper_command
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'web_scraper',
                web_scraper_command,
                description='网页抓取工具（增强版 web_search）',
                examples=[
                    '/web_scraper --url "https://example.com"',
                    '/web_scraper --url "https://example.com" --format markdown'
                ]
            )
            results['commands_added'] += 1
            results['skills']['web_scraper'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['web_scraper'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 9. stuck_helper (Part C - 待实现)
    try:
        from .stuck_helper import stuck_help_command
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'stuck_help',
                stuck_help_command,
                description='卡住求助工具',
                examples=[
                    '/stuck_help',
                    '/stuck_help --hint "错误信息"'
                ]
            )
            results['commands_added'] += 1
            results['skills']['stuck_helper'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['stuck_helper'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    # 10. simplify (Part C - 待实现)
    try:
        from .simplify import simplify_command
        if hasattr(instance, 'command_system'):
            instance.command_system.register_command(
                'simplify',
                simplify_command,
                description='简化任务描述',
                examples=[
                    '/simplify --text "复杂的任务描述..."',
                    '/simplify --task "实现一个包含用户认证、数据库连接、API 端点的完整后端服务"'
                ]
            )
            results['commands_added'] += 1
            results['skills']['simplify'] = {'status': 'success'}
        else:
            raise Exception("command_system 不存在")
    except Exception as e:
        results['skills']['simplify'] = {'status': 'failed', 'error': str(e)}
        results['success'] = False

    return results


def apply_week13_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    应用 Week 13 补丁（增强 __init__ 模式）

    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类
        EnhancedYunisi_class: EnhancedYunisi 类
    """
    print("\n" + "=" * 60)
    print("Week 13 补丁加载（实例级注册）")
    print("Part A: debug_enhanced + batch_execute + code_review + quick_fix")
    print("Part B: remember + memory_search + memory_cleanup")
    print("Part C: web_scraper + stuck_helper + simplify (部分待实现)")
    print("=" * 60)

    # 增强 __init__ 方法
    original_suxiao_init = EnhancedSuXiao_class.__init__
    original_yunisi_init = EnhancedYunisi_class.__init__

    def enhanced_suxiao_init(self, *args, **kwargs):
        print("  [ENHANCED_INIT] 苏晓开始增强初始化")
        original_suxiao_init(self, *args, **kwargs)
        print("  [ENHANCED_INIT] 原始 init 完成")
        # 在 __init__ 完成后应用 Week 13 补丁
        if hasattr(self, 'command_system'):
            print("[苏晓] 应用 Week 13 Part A+B+C 补丁...")
            results = apply_week13_patch_to_instance(self)
            if results['success']:
                print(f"[苏晓] ✅ Week 13 补丁应用完成 (+{results['commands_added']} 个命令)")
            else:
                print(f"[苏晓] ⚠️ Week 13 部分技能注册失败")
        else:
            print("[苏晓] ⚠️ command_system 不存在，跳过 Week 13 补丁")

    def enhanced_yunisi_init(self, *args, **kwargs):
        original_yunisi_init(self, *args, **kwargs)
        # 在 __init__ 完成后应用 Week 13 补丁
        if hasattr(self, 'command_system'):
            print("\n[尤妮丝] 应用 Week 13 Part A+B+C 补丁...")
            results = apply_week13_patch_to_instance(self)
            if results['success']:
                print(f"[尤妮丝] ✅ Week 13 补丁应用完成 (+{results['commands_added']} 个命令)")
            else:
                print(f"[尤妮丝] ⚠️ Week 13 部分技能注册失败")
        else:
            print("[尤妮丝] ⚠️ command_system 不存在，跳过 Week 13 补丁")

    # 替换 __init__ 方法
    EnhancedSuXiao_class.__init__ = enhanced_suxiao_init
    EnhancedYunisi_class.__init__ = enhanced_yunisi_init

    print("\n" + "=" * 60)
    print("Week 13 补丁钩子已安装")
    print("将在实例化时注册以下命令（Part A+B 已完成，Part C 待实现）:")
    print("  🔍 debug_enhanced - 系统诊断")
    print("  ⚡ batch_run - 批量执行")
    print("  📝 code_review - 代码审查")
    print("  🔧 quick_fix - 快速修复")
    print("  🧠 memory_review - 记忆审查")
    print("  🔎 memory_search - 记忆搜索")
    print("  🗑️  memory_cleanup - 记忆清理")
    print("  🌐 web_scraper - 网页抓取 (待实现)")
    print("  ❓ stuck_helper - 卡住求助 (待实现)")
    print("  ✨ simplify - 简化任务 (待实现)")
    print("=" * 60 + "\n")


# 兼容性：支持直接导入
__all__ = ['apply_week13_patch', 'apply_week13_patch_to_instance']


if __name__ == "__main__":
    print("Week 13 补丁加载器（测试模式）")
    print("需要在 clawx_integration 中调用 apply_week13_patch()")
