#!/usr/bin/env python3
"""
ClawX 集成状态快速检查（Smoke Test）

检查 Week 1-10 补丁是否全部生效：
- 命令数
- MCP 激活
- 自动记忆
- Orchestrator
- 配置/审计
- 日志路径

运行：
    cd /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant
    python3 smoke_test.py
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault('USER', 'demo')

def main():
    from clawx_integration import EnhancedSuXiao

    print("=" * 60)
    print("ClawX 集成 Smoke Test (Week 1-13)")
    print("=" * 60)

    agent = EnhancedSuXiao()

    # 检查 Week 12 新增命令
    commands = agent.command_system.commands
    has_skillify = 'skillify' in commands
    has_verify = 'verify_task' in commands
    has_update_config = 'update_config' in commands
    
    # 检查 Week 13 新增命令 (10 个)
    has_debug = 'debug_enhanced' in commands
    has_batch = 'batch_run' in commands
    has_review = 'code_review' in commands
    has_quickfix = 'quick_fix' in commands
    has_mem_review = 'memory_review' in commands
    has_mem_search = 'memory_search' in commands
    has_mem_cleanup = 'memory_cleanup' in commands
    has_web_scraper = 'web_scraper' in commands
    has_stuck = 'stuck_help' in commands
    has_simplify = 'simplify' in commands

    # Week 14 Day 3 新增命令 (5 个)
    has_git_merge = 'git_merge' in commands
    has_git_stash_pop = 'git_stash_pop' in commands
    has_disk_usage = 'disk_usage' in commands
    has_network_diag = 'network_diag' in commands
    has_env_check = 'env_check' in commands

    
    # Week 15 新增命令 (7 个)
    has_git_remote_manage = 'git_remote_manage' in commands
    has_git_branch_manage = 'git_branch_manage' in commands
    has_http_client = 'http_client' in commands
    has_websocket_test = 'websocket_test' in commands
    has_process_monitor_adv = 'process_monitor_adv' in commands
    has_disk_analyze = 'disk_analyze' in commands
    has_config_validate = 'config_validate' in commands

    
    # Week 16 新增命令 (3 个)
    has_skill_deps = 'skill_deps' in commands
    has_skill_check = 'skill_check' in commands
    
    # Week 14 检查（架构完善）
    has_skill_registry = hasattr(agent, '_skill_registry')
    # 尝试获取 registry 中的技能数量
    skill_registry_skills = 0
    if has_skill_registry:
        try:
            registry = agent._skill_registry
            skill_registry_skills = len(registry.list_skills())
        except Exception:
            pass
    
    week13_total = sum([
        has_debug, has_batch, has_review, has_quickfix,
        has_mem_review, has_mem_search, has_mem_cleanup,
        has_web_scraper, has_stuck, has_simplify
    ])

    checks = {
        "总命令数": len(commands),
        "MCP 激活": hasattr(agent, '_mcp_adapter') and agent._mcp_adapter is not None,
        "自动记忆": hasattr(agent, '_auto_memory') and agent._auto_memory is not None,
        "Orchestrator": hasattr(agent, '_orchestrator') and agent._orchestrator is not None,
        "配置管理器": hasattr(agent, '_config'),
        "审计日志": hasattr(agent, '_audit'),
        "Week 12 - skillify": has_skillify,
        "Week 12 - verify": has_verify,
        "Week 12 - updateConfig": has_update_config,
        "Week 13 - debug_enhanced": has_debug,
        "Week 13 - batch_run": has_batch,
        "Week 13 - code_review": has_review,
        "Week 13 - quick_fix": has_quickfix,
        "Week 13 - memory_review": has_mem_review,
        "Week 13 - memory_search": has_mem_search,
        "Week 13 - memory_cleanup": has_mem_cleanup,
        "Week 13 - web_scraper": has_web_scraper,
        "Week 13 - stuck_help": has_stuck,
        "Week 13 - simplify": has_simplify,
        "Week 14 - Skill Registry": has_skill_registry,
        "Week 14 - Registry Skills Count": skill_registry_skills >= 10,  # 至少应发现 10 个技能
        "Week 14 - git_merge": has_git_merge,
        "Week 15 - git_remote_manage": has_git_remote_manage,
        "Week 15 - git_branch_manage": has_git_branch_manage,
        "Week 15 - http_client": has_http_client,
        "Week 15 - websocket_test": has_websocket_test,
        "Week 15 - process_monitor_adv": has_process_monitor_adv,
        "Week 15 - disk_analyze": has_disk_analyze,
        "Week 15 - config_validate": has_config_validate,
        "Week 16 - skill_deps": has_skill_deps,
        "Week 16 - skill_check": has_skill_check,
        "Week 14 - git_stash_pop": has_git_stash_pop,
        "Week 14 - disk_usage": has_disk_usage,
        "Week 14 - network_diag": has_network_diag,
        "Week 14 - env_check": has_env_check,
    }

    # 日志路径检查
    logfile = getattr(getattr(agent, '_logger', None), 'log_file', None)
    log_ok = logfile is not None and '/tmp/' in str(logfile)

    print("\n检查结果：")
    ok_all = True
    for name, ok in checks.items():
        status = "✅" if ok else "❌"
        print(f"  {status} {name}")
        if not ok:
            ok_all = False

    print(f"  {'✅' if log_ok else '❌'} 日志目录 (tmp)")
    if logfile:
        print(f"     路径: {logfile}")
    
    # Week 13 完成度摘要
    week13_total = sum([
        has_debug, has_batch, has_review, has_quickfix,
        has_mem_review, has_mem_search, has_mem_cleanup,
        has_web_scraper, has_stuck, has_simplify
    ])
    print(f"\n📊 Week 13 完成度：{week13_total}/10")
    if week13_total == 10:
        print(f"  ✅ 全部完成！")
    else:
        print(f"  ⚠️  还有 {10 - week13_total} 个技能待实现")
    
    # Week 14 架构检查
    print(f"\n🔧 Week 14 架构检查:")
    print(f"  {'✅' if has_skill_registry else '❌'} Skill Registry 可用")
    if skill_registry_skills > 0:
        print(f"     已注册 {skill_registry_skills} 个技能到 Registry")
    
    print("\n" + "=" * 60)
    if ok_all and log_ok:
        print("🎉 所有核心组件已就绪，集成成功！")
    else:
        print("⚠️  部分组件未就绪，请查看上方日志")
    print("=" * 60)

    return ok_all and log_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
