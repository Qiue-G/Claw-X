"""
Week 5 补丁模块 - 非侵入式集成到 clawx_integration.py

不修改原始文件，通过 monkey-patch 方式添加命令到 Existing EnhancedSuXiao/EnhancedYunisi

使用方法:
    from week5_enhancements.week5_patch import apply_week5_patch
    apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)
"""

import sys
import os
import traceback
from pathlib import Path
from typing import Type

WEEK5_DIR = Path(__file__).parent
sys.path.insert(0, str(WEEK5_DIR))

# 导入 Week 5 组件（使用绝对路径避免相对导入问题）
try:
    from security_v2 import bash_command_handler_enhanced_v2, enhanced_security_check
    from week5_file_tools import WEEK5_FILE_TOOLS
    from week5_git_tools import WEEK5_GIT_TOOLS
    from week5_system_tools import WEEK5_SYSTEM_TOOLS
    HAS_WEEK5_MODULES = True
except ImportError as e:
    print(f"⚠️  Week 5 模块加载失败: {e}")
    HAS_WEEK5_MODULES = False


def apply_week5_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    将 Week 5 功能补丁到现有的 Agent 类
    
    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类（未实例化）
        EnhancedYunisi_class: EnhancedYunisi 类（未实例化）
    """
    if not HAS_WEEK5_MODULES:
        print("❌ Week 5 模块不可用，跳过补丁")
        return False
    
    print("🔧 正在应用 Week 5 补丁...")
    
    # 1. 增强 bash 处理器（替换 Week 3 版本）
    _patch_bash_handler(EnhancedSuXiao_class)
    _patch_bash_handler(EnhancedYunisi_class)
    
    # 2. 注册新增命令
    _register_week5_commands(EnhancedSuXiao_class)
    _register_week5_commands(EnhancedYunisi_class)
    
    # 3. 注入工具编排器（可选，Day 4 功能）
    try:
        from tool_orchestrator import AgentToolOrchestrator
        _inject_orchestrator(EnhancedSuXiao_class, AgentToolOrchestrator)
        _inject_orchestrator(EnhancedYunisi_class, AgentToolOrchestrator)
    except ImportError:
        print("⚠️  工具编排器未就绪（Day 4）")
    
    print("✅ Week 5 补丁应用完成！新增 15 个命令，增强 Bash 安全")
    return True


def _patch_bash_handler(agent_class):
    """替换 bash 命令处理器为 v2 增强版"""
    # 检查类是否有 __init__ 方法
    if not hasattr(agent_class, '_bash_command_wrapper'):
        print(f"⚠️  {agent_class.__name__} 缺少 bash wrapper，跳过")
        return
    
    # 替换处理函数
    original = getattr(agent_class, '_bash_command_wrapper', None)
    if original:
        setattr(agent_class, '_bash_command_wrapper', bash_command_handler_enhanced_v2)
        print(f"  ✅ {agent_class.__name__}: bash 处理器升级到 v2")


def _register_week5_commands(agent_class):
    """注册 Week 5 新命令到 Agent 类（延迟到实例化时注册）"""
    all_tools = {}
    all_tools.update(WEEK5_FILE_TOOLS)
    all_tools.update(WEEK5_GIT_TOOLS)
    all_tools.update(WEEK5_SYSTEM_TOOLS)

    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)

        if not hasattr(self, 'command_system'):
            return

        registered = 0
        for cmd_name, cmd_info in all_tools.items():
            if cmd_name not in self.command_system.commands:
                self.command_system.register_command(cmd_name, cmd_info['handler'])
                registered += 1

        if registered > 0:
            print(f"  ✅ {agent_class.__name__}: 注册了 {registered} 个 Week 5 命令")

    agent_class.__init__ = patched_init
    print(f"  ✅ {agent_class.__name__}: __init__ 已打补丁，实例化时注册 {len(all_tools)} 个 Week 5 命令")


def _inject_orchestrator(agent_class, orchestrator_class):
    """注入工具编排器（延迟到实例化时）"""
    original_init = agent_class.__init__

    def patched_init(self, *args, **kwargs):
        original_init(self, *args, **kwargs)
        if hasattr(self, 'command_system'):
            self.tool_orchestrator = orchestrator_class(self)
            print(f"  ✅ {agent_class.__name__}: 工具编排器已启用")

    agent_class.__init__ = patched_init


# ==================== 快速测试 ====================

def test_week5_patch():
    """测试补丁功能"""
    print("🧪 测试 Week 5 补丁")
    
    # 尝试导入 clawx_integration
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi
        print("✅ 成功导入 EnhancedSuXiao/Yunisi")
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    
    # 应用补丁
    success = apply_week5_patch(EnhancedSuXiao, EnhancedYunisi)
    if not success:
        return False
    
    # 测试实例化（触发命令注册）
    print("\n🔍 测试实例化 EnhancedSuXiao...")
    try:
        agent = EnhancedSuXiao()
        commands = agent.command_system.commands
        week5_cmds = [name for name in commands.keys() if any(
            name.startswith(prefix) for prefix in ['mkdir', 'rm', 'mv', 'cp', 'chmod',
                                                   'git_add', 'git_rebase', 'git_cherry_pick', 'git_stash',
                                                   'ps', 'top', 'env', 'whoami', 'ping', 'curl']
        )]
        
        print(f"✅ 实例化成功，Week 5 命令数: {len(week5_cmds)}")
        print(f"   命令: {', '.join(sorted(week5_cmds))}")
        
        if len(week5_cmds) >= 15:
            print("🎉 补丁生效正常！")
            return True
        else:
            print(f"⚠️  预期 15+ 命令，实际 {len(week5_cmds)}")
            return False
            
    except Exception as e:
        print(f"❌ 实例化失败: {e}")
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_week5_patch()
    exit(0 if success else 1)