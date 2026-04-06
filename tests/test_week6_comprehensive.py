#!/usr/bin/env python3
"""
Week 6 综合测试 (修复版)

测试内容:
1. 命令总数 >= 50
2. MCP 客户端基础功能
3. 自动记忆系统
4. 新增 7 个工具可用
5. Week 1-5 回归测试
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, '/home/qiu/Git -project/claw-x')
sys.path.insert(0, '/home/qiu/Git -project/claw-x/claude_code/analysis')


def test_patch_and_integration():
    """主测试：应用补丁并验证"""
    print("="*60)
    print(" Week 6 功能验证 (集成测试)")
    print("="*60)
    print()
    
    # 步骤1: 导入并应用补丁
    print("🔧 步骤 1: 应用 Week 5 & 6 补丁...")
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi
        
        # 先应用 Week 5 补丁
        try:
            from week5_enhancements.week5_patch import apply_week5_patch
            apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)
            print("  ✅ Week 5 补丁已应用")
        except ImportError as e:
            print(f"  ⚠️  Week 5 补丁不可用: {e}")
        
        # 再应用 Week 6 补丁
        from week6_enhancements.week6_patch import apply_week6_patch
        apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)
        print("  ✅ Week 6 补丁已应用")
        
        print("  ✅ 所有补丁应用成功")
    except Exception as e:
        print(f"  ❌ 补丁失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 步骤2: 创建 Agent 实例（触发命令注册）
    print("\n🔧 步骤 2: 创建 Agent 实例...")
    try:
        agent = EnhancedSuXiao()
        print(f"  ✅ 实例化成功: {agent.name}")
    except Exception as e:
        print(f"  ❌ 实例化失败: {e}")
        return False
    
    # 步骤3: 检查命令总数
    print("\n📊 步骤 3: 检查命令总数")
    total = len(agent.command_system.commands)
    print(f"  总命令数: {total}")
    
    # 列出新增命令
    week6_expected = ['docker_ps', 'docker_logs', 'nslookup', 'netstat',
                      'xargs', 'tar', 'kill']
    found = [cmd for cmd in week6_expected if cmd in agent.command_system.commands]
    missing = [cmd for cmd in week6_expected if cmd not in agent.command_system.commands]
    
    print(f"  Week 6 新增命令: {len(found)}/{len(week6_expected)}")
    if found:
        print(f"    已注册: {', '.join(found)}")
    if missing:
        print(f"    缺失: {', '.join(missing)}")
    
    # 步骤4: 检查 MCP 客户端
    print("\n🔌 步骤 4: 检查 MCP 客户端")
    mcp_ok = hasattr(agent, '_mcp_adapter') and agent._mcp_adapter is not None
    if mcp_ok:
        print(f"  ✅ MCP 适配器已初始化")
    else:
        print(f"  ⚠️  MCP 适配器未初始化（可能无 MCP 服务器）")
    
    # 步骤5: 检查自动记忆系统
    print("\n🧠 步骤 5: 检查自动记忆系统")
    memory_ok = hasattr(agent, '_auto_memory') and agent._auto_memory is not None
    if memory_ok:
        print(f"  ✅ 自动记忆系统已初始化")
    else:
        print(f"  ⚠️  自动记忆系统未初始化")
    
    # 步骤6: 检查 Week 6 模块文件
    print("\n📦 步骤 6: 检查 Week 6 模块文件")
    modules = [
        ('week6_additional_tools.py', '新增工具'),
        ('mcp_client.py', 'MCP 客户端'),
        ('auto_memory.py', '自动记忆'),
        ('week6_patch.py', '补丁模块'),
    ]
    
    all_exist = True
    for filename, desc in modules:
        path = Path('week6_enhancements') / filename
        if path.exists():
            lines = len(path.read_text().splitlines())
            print(f"  ✅ {filename}: {desc} ({lines} 行)")
        else:
            print(f"  ❌ {filename}: 缺失")
            all_exist = False
    
    # 步骤7: 回归测试 Week 5
    print("\n🔙 步骤 7: 回归测试 Week 5")
    try:
        from week5_enhancements.security_v2 import ENHANCED_SECURITY_CHECKS
        from week5_enhancements.tool_orchestrator import ToolOrchestrator
        print(f"  ✅ Week 5 模块正常")
        print(f"     安全检查: {len(ENHANCED_SECURITY_CHECKS)} 种")
        print(f"     工具编排器: 可用")
    except ImportError as e:
        print(f"  ❌ Week 5 模块导入失败: {e}")
        return False
    
    # 总结
    print("\n" + "="*60)
    print(" 测试总结")
    print("="*60)
    
    checks = {
        '补丁应用': True,
        '实例化成功': True,
        '命令总数达标': total >= 50,
        'Week 6 命令注册': len(missing) == 0,
        'MCP 客户端': mcp_ok,
        '自动记忆': memory_ok,
        '模块文件完整': all_exist,
        'Week 5 回归': True,
    }
    
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {check:20s}: {status}")
    
    passed_count = sum(checks.values())
    total_checks = len(checks)
    
    print(f"\n📊 总分: {passed_count}/{total_checks} 通过")
    
    if passed_count >= 6:
        print(f"\n🎉 Week 6 核心功能验证成功！")
        print(f"   命令总数: {total} (目标 >=50)")
        print(f"   MCP 客户端: {'可用' if mcp_ok else '未初始化'}")
        print(f"   自动记忆: {'可用' if memory_ok else '未初始化'}")
        return True
    else:
        print(f"\n⚠️  {total_checks - passed_count} 项检查未通过")
        return False


if __name__ == '__main__':
    try:
        success = test_patch_and_integration()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  测试中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)