"""
Week 14 补丁加载器

职责:
- 注册 Skill Registry 到 agent
- 自动发现并注册所有技能（扫描 enhancements/ 目录）
- 初始化 SkillUsageTracker（命令执行追踪）
- 注册 /usage_stats 查询命令
- 提供热重载检测器接口（Week 14 Day 2 MVP）

注意：使用增强 __init__ 模式，在实例化时激活
"""

import sys
import os
import time
import traceback
from pathlib import Path
from typing import Type, Any, Optional
import json

import yaml

try:
    from enhancements.week14_skills.skill_registry import get_skill_registry, SkillRegistry
    from enhancements.week14_skills.skill_usage_tracker import get_usage_tracker, SkillUsageTracker
    from enhancements.week14_skills.skill_change_detector import get_skill_change_detector, SkillChangeDetector
    from enhancements.week14_skills.skill_improver import get_skill_improver_instance, SkillImprover
except ImportError as e:
    print(f"[Week14] 导入组件失败: {e}")
    get_skill_registry = None
    get_usage_tracker = None
    get_skill_change_detector = None
    get_skill_improver_instance = None


def _discover_and_register_skills(instance) -> int:
    base_dir = Path(__file__).parent.parent.parent
    enhancements_dir = base_dir / 'enhancements'
    
    if not enhancements_dir.exists():
        print("[SkillRegistry] enhancements 目录不存在，跳过自动发现")
        return 0
    
    registry = get_skill_registry()
    registered_count = 0
    
    skill_dirs = list(enhancements_dir.glob('week*_skills/'))
    
    for skill_dir in skill_dirs:
        py_files = list(skill_dir.glob('*.py'))
        for py_file in py_files:
            if py_file.name.startswith('_') or py_file.name == '__init__.py':
                continue
            if py_file.name.endswith('_patch.py'):
                continue
            
            try:
                metadata = _extract_metadata_from_file(py_file)
                if metadata:
                    registry.register(metadata, metadata.commands)
                    registered_count += 1
            except Exception as e:
                print(f"[SkillRegistry] 警告: 处理 {py_file.name} 失败: {e}")
    
    print(f"[SkillRegistry] 自动发现完成，已注册 {registered_count} 个技能")
    return registered_count


def _extract_metadata_from_file(filepath: Path):
    from enhancements.week14_skills.skill_registry import SkillMetadata
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    start_marker = '"""---'
    end_marker = '---"""'
    start = content.find(start_marker)
    if start == -1:
        return None
    
    end = content.find(end_marker, start + len(start_marker))
    if end == -1:
        return None
    
    yaml_str = content[start + len(start_marker):end].strip()
    
    try:
        data = yaml.safe_load(yaml_str) if yaml_str else {}
        if not data:
            return None
        
        data.setdefault('version', '1.0.0')
        data.setdefault('author', 'ClawX Team')
        data.setdefault('tags', [])
        data.setdefault('commands', [])
        
        return SkillMetadata(**data)
    except Exception as e:
        print(f"[SkillRegistry] 解析 {filepath.name} front matter 失败: {e}")
        return None


def _wrap_command_execution(instance):
    if not hasattr(instance, 'command_system'):
        print("[SkillUsageTracker] command_system 不存在，跳过包装")
        return False
    
    original_execute = instance.command_system.execute_command
    
    def tracked_execute(command_name: str, args=None, context=None, **kwargs):
        start_time = time.perf_counter()
        success = False
        try:
            result = original_execute(command_name, args, context, **kwargs)
            success = True
            return result
        except Exception:
            raise
        finally:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            try:
                from enhancements.week14_skills.skill_usage_tracker import get_usage_tracker
                tracker = get_usage_tracker()
                if tracker:
                    # args 可能是 dict 或 str，转为字符串摘要
                    args_summary = str(args)[:100] if args else ''
                    tracker.record_call(
                        command_name=command_name,
                        success=success,
                        time_ms=elapsed_ms,
                        metadata={'args_summary': args_summary}
                    )
            except Exception:
                pass
    
    instance.command_system.execute_command = tracked_execute
    print("[SkillUsageTracker] execute_command 包装完成")
    return True


def _register_usage_stats_command(instance):
    if not hasattr(instance, 'command_system'):
        return False
    
    def usage_stats_command(args: str = "", **kwargs):
        try:
            from enhancements.week14_skills.skill_usage_tracker import get_usage_tracker
            tracker = get_usage_tracker()
            if not tracker:
                return "❌ Usage Tracker 未初始化"
            
            parts = args.strip().split()
            subcmd = parts[0] if parts else ''
            
            if subcmd == 'slow':
                slow_cmds = tracker.get_slow_commands()
                if not slow_cmds:
                    return "✅ 没有发现慢命令（>1s）"
                lines = ["🐢 慢命令 Top 5:"]
                for i, c in enumerate(slow_cmds[:5], 1):
                    lines.append(f"  {i}. `{c['command']}` - {c['avg_time_ms']} ms ({c['total']} 次调用)")
                return '\n'.join(lines)
            
            elif subcmd == 'errors':
                error_cmds = tracker.get_error_prone_commands()
                if not error_cmds:
                    return "✅ 没有发现高错误率命令"
                lines = ["⚠️  高错误率命令 Top 5:"]
                for i, c in enumerate(error_cmds[:5], 1):
                    lines.append(f"  {i}. `{c['command']}` - {c['fail_rate']}% 失败率 ({c['total']} 次，失败 {c['fail']})")
                return '\n'.join(lines)
            
            elif subcmd == 'export' and len(parts) > 1:
                filepath = Path(parts[1])
                success = tracker.export_json(filepath)
                return f"✅ 已导出到 {filepath}" if success else f"❌ 导出失败"
            
            else:
                stats = tracker.get_stats(limit=10)
                summary = tracker.get_summary()
                lines = [
                    "📊 命令使用统计",
                    f"• 追踪命令数: {summary['tracked_commands']}",
                    f"• 总调用次数: {summary['total_calls']}",
                    f"• 成功率: {summary['success_rate']}%",
                    "",
                    "🏆 最常用命令 Top 10:"
                ]
                for cmd, total in stats['commands'][:10]:
                    lines.append(f"  - `{cmd}`: {total} 次")
                return '\n'.join(lines)
        
        except Exception as e:
            return f"❌ 查询失败: {e}"
    
    instance.command_system.register_command(
        name='usage_stats',
        handler=usage_stats_command,
        description='查询命令使用统计、慢命令、错误率报告',
        examples=['/usage_stats', '/usage_stats slow', '/usage_stats errors', '/usage_stats export /tmp/usage.json']
    )
    print("[Week14] 命令已注册: usage_stats")
    return True


def _register_improve_command(instance):
    if not hasattr(instance, 'command_system'):
        return False
    
    def skill_improve_command(args: str = "", **kwargs):
        try:
            from enhancements.week14_skills.skill_improver import get_skill_improver_instance
            improver = get_skill_improver_instance()
            if not improver:
                return "❌ Skill Improver 未初始化"
            
            parts = args.strip().split()
            
            if parts and parts[0] == 'export':
                filepath = Path(f"/tmp/skill-improve-{int(time.time())}.md")
                success = improver.export_markdown_report(filepath)
                return f"✅ 报告已导出: {filepath}" if success else f"❌ 导出失败"
            
            analysis = improver.analyze()
            
            lines = [
                "🔍 " + analysis['summary'].split('\n')[0],
                "",
                analysis['summary'],
                "",
            ]
            
            if analysis['recommendations']:
                lines.append("📋 建议详情（前 5 项）:")
                for i, rec in enumerate(analysis['recommendations'][:5], 1):
                    lines.append(f"{i}. [`{rec['command']}`] {rec['suggestion']}")
                    lines.append(f"   🎯 优先级: {rec['priority']}")
                lines.append("")
                lines.append("💡 使用 /skill_improve export 导出完整报告")
            else:
                lines.append("🎉 没有发现需要改进的问题！")
            
            return '\n'.join(lines)
        
        except Exception as e:
            return f"❌ 分析失败: {e}\n{traceback.format_exc()}"
    
    instance.command_system.register_command(
        name='skill_improve',
        handler=skill_improve_command,
        description='生成技能优化建议报告',
        examples=['/skill_improve', '/skill_improve export']
    )
    print("[Week14] 命令已注册: skill_improve")
    return True


def _register_reload_command(instance):
    if not hasattr(instance, 'command_system'):
        return False
    
    def skill_reload_command(args: str = "", **kwargs):
        try:
            detector = get_skill_change_detector()
            if not detector:
                return "❌ SkillChangeDetector 未初始化"
            
            parts = args.strip().split()
            
            if not parts:
                count = detector.reload_all_changed()
                return f"✅ 已重载 {count} 个技能文件（建议重启以完全生效）" if count else "✅ 没有检测到变化"
            
            subcmd = parts[0]
            
            if subcmd == 'watch':
                success = detector.start_auto_watch()
                if success:
                    return "🟢 自动监视已启动，文件变化时将自动重载"
                else:
                    return "⚠️  自动监视启动失败（可能未安装 watchdog）"
            
            elif subcmd == 'stop':
                detector.stop_auto_watch()
                return "🔴 自动监视已停止"
            
            else:
                return "❌ 未知命令。用法: /skill_reload, /skill_reload watch, /skill_reload stop"
        
        except Exception as e:
            return f"❌ 重载失败: {e}"
    
    instance.command_system.register_command(
        name='skill_reload',
        handler=skill_reload_command,
        description='手动触发技能热重载或启动自动监视',
        examples=['/skill_reload', '/skill_reload watch', '/skill_reload stop']
    )
    print("[Week14] 命令已注册: skill_reload")
    return True


def apply_week14_patch_to_instance(instance: Any) -> dict:
    results = {
        'success': True,
        'skills': {},
        'commands_added': 0
    }
    
    try:
        # 延迟导入：在运行时打破循环依赖
        global get_skill_registry, get_usage_tracker, get_skill_change_detector, get_skill_improver_instance
        from enhancements.week14_skills.skill_registry import get_skill_registry
        from enhancements.week14_skills.skill_usage_tracker import get_usage_tracker
        from enhancements.week14_skills.skill_change_detector import get_skill_change_detector
        from enhancements.week14_skills.skill_improver import get_skill_improver
        get_skill_improver_instance = get_skill_improver
        
        if get_skill_registry is None:
            raise ImportError("SkillRegistry 未就绪")
        registry = get_skill_registry()
        
        discovered = _discover_and_register_skills(instance)
        results['commands_added'] += discovered
        results['skills']['skill_registry'] = {'status': 'success', 'count': discovered}
        
        print(f"[苏晓] ✅ Skill Registry 已激活（发现 {discovered} 个技能）")
        
        if get_usage_tracker:
            tracker = get_usage_tracker()
            if _wrap_command_execution(instance):
                print("[苏晓] ✅ Usage Tracker 已激活（命令执行追踪中）")
                results['skills']['usage_tracker'] = {'status': 'success'}
            else:
                print("[苏晓] ⚠️ Usage Tracker 包装失败")
                results['skills']['usage_tracker'] = {'status': 'warning'}
        else:
            print("[苏晓] ⚠️ Usage Tracker 不可用")
        
        new_commands = 0
        
        if _register_usage_stats_command(instance):
            new_commands += 1
        
        if _register_improve_command(instance):
            new_commands += 1
        
        if _register_reload_command(instance):
            new_commands += 1
        
        results['commands_added'] += new_commands
        results['skills']['commands'] = {'status': 'success', 'count': new_commands}
        
        print(f"[苏晓] ✅ Week 14 Day 2 补丁完成（+{new_commands} 个命令）")
        
        instance._skill_registry = registry
        # Day 3: Git/System 技能 (5个)
        day3_new_commands = 0
        day3_skills = [
            ('git_merge', 'git_merge_command', '安全合并分支（冲突检测 + 自动提交）'),
            ('git_stash_pop', 'git_stash_pop_command', '应用暂存区并清理'),
            ('disk_usage', 'disk_usage_command', '磁盘空间检查（human-readable + 大文件定位）'),
            ('network_diag', 'network_diag_command', '网络诊断（ping + DNS + 路由）'),
            ('env_check', 'env_check_command', '环境变量/配置检查'),
        ]
        
        for skill_name, func_name, description in day3_skills:
            try:
                module = __import__(f'enhancements.week14_skills.{skill_name}', fromlist=[func_name])
                func = getattr(module, func_name)
                instance.command_system.register_command(
                    name=skill_name,
                    handler=func,
                    description=description,
                    examples=[f'/{skill_name}']
                )
                day3_new_commands += 1
                print(f"[苏晓] ✅ Day 3 技能已注册: {skill_name}")
            except Exception as e:
                print(f"[苏晓] ⚠️ Day 3 技能 {skill_name} 注册失败: {e}")
        
        results['commands_added'] += day3_new_commands
        if day3_new_commands > 0:
            results['skills']['day3_skills'] = {'status': 'success', 'count': day3_new_commands}
            print(f"[苏晓] ✅ Week 14 Day 3 补丁完成（+{day3_new_commands} 个命令）")
        
        instance._skill_registry = registry
        instance._usage_tracker = tracker if get_usage_tracker else None
        instance._skill_improver = get_skill_improver_instance() if get_skill_improver_instance else None
        instance._change_detector = get_skill_change_detector(instance) if get_skill_change_detector else None
        
    except Exception as e:
        print(f"[苏晓] ⚠️ Week 14 补丁失败: {e}")
        traceback.print_exc()
        results['success'] = False
        results['error'] = str(e)
    
    return results


def apply_week14_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    print("\n" + "=" * 60)
    print("Week 14 补丁加载（架构完善）")
    print("Day 1+2: Skill Registry + Usage Tracking + Hot Reload (MVP)")
    print("=" * 60)
    
    original_suxiao_init = EnhancedSuXiao_class.__init__
    original_yunisi_init = EnhancedYunisi_class.__init__
    
    def enhanced_suxiao_init(self, *args, **kwargs):
        original_suxiao_init(self, *args, **kwargs)
        if hasattr(self, 'command_system'):
            print("[苏晓] 应用 Week 14 完整补丁...")
            results = apply_week14_patch_to_instance(self)
            self._skill_registry = get_skill_registry()
        else:
            print("[苏晓] ⚠️ command_system 不存在，跳过 Week 14 补丁")
    
    def enhanced_yunisi_init(self, *args, **kwargs):
        original_yunisi_init(self, *args, **kwargs)
        if hasattr(self, 'command_system'):
            print("\n[尤妮丝] 应用 Week 14 完整补丁...")
            results = apply_week14_patch_to_instance(self)
            self._skill_registry = get_skill_registry()
        else:
            print("[尤妮丝] ⚠️ command_system 不存在，跳过 Week 14 补丁")
    
    EnhancedSuXiao_class.__init__ = enhanced_suxiao_init
    EnhancedYunisi_class.__init__ = enhanced_yunisi_init
    
    print("\n" + "=" * 60)
    print("Week 14 补丁钩子已安装")
    print("将在实例化时注册以下功能:")
    print("  📚 Skill Registry - 技能统一注册与管理")
    print("  📝 YAML front matter - 元数据标准化")
    print("  📊 Usage Tracker - 命令执行统计与追踪")
    print("  🔄 Hot Reload - 技能文件变化检测与重载（MVP）")
    print("  💡 Skill Improver - 自动生成优化建议")
    print("=" * 60 + "\n")


__all__ = ['apply_week14_patch', 'apply_week14_patch_to_instance']


if __name__ == "__main__":
    print("Week 14 补丁加载器（测试模式）")
    print("需要在 load_all_patches.py 最后加载")
