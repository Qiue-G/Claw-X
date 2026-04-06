"""
Week 7: MCP 内置服务同步激活(零依赖)

核心修复:
- Week 6 的 _init_mcp_client 是 async,在同步 __init__ 中永远不会执行
- 内置服务 (BuiltinFilesystemServer/BuiltinGitHubServer) 是纯 Python,不需要 async
- 本模块提供同步激活路径,确保 agent 实例化时立即获得 13 个 MCP 工具

调用链:
  EnhancedSuXiao()
    → __init__ (原始)
    → Week 5 patched_init (+15 命令)
    → Week 6 patched_init (+7 命令)
    → Week 7 patched_init (+13 MCP 内置工具) ← 本模块
    = 总计 63 命令
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional

PROJECT_ROOT = Path(__file__).parent.parent
WEEK6_DIR = PROJECT_ROOT / 'week6_enhancements'


def activate_builtin_mcp_sync(agent):
    """
    同步激活内置 MCP 服务并注册到 agent.command_system

    这是核心函数:将 Week 6 的异步 MCP 初始化改为同步执行,
    确保 agent 实例化完成后立即可用 13 个内置工具。

    Args:
        agent: 已实例化的 Agent 对象(需有 command_system 属性)

    Returns:
        int: 成功注册的工具数量
    """
    if not hasattr(agent, 'command_system'):
        return 0

    registered = 0

    try:
        # 关键修复:确保加载 week6_enhancements 版本(而非 claude_code/analysis 旧版本)
        # 问题:如果之前已导入过 mcp_client,Python 会使用 sys.modules 缓存(可能是旧版本)
        # 解决:1) 清除缓存 2) 确保 week6 路径在 sys.path 最前面

        week6_path = str(WEEK6_DIR)

        # 步骤 1: 从 sys.modules 中移除可能存在的旧缓存
        for mod_name in list(sys.modules.keys()):
            if mod_name == 'mcp_client' or mod_name.startswith('mcp_client.'):
                del sys.modules[mod_name]

        # 步骤 2: 确保 week6_enhancements 在 sys.path[0] (最高优先级)
        if week6_path in sys.path:
            sys.path.remove(week6_path)
        sys.path.insert(0, week6_path)

        # 步骤 3: 现在导入一定会找到 week6 版本
        from mcp_client import (
            BuiltinFilesystemServer,
            BuiltinGitHubServer,
            MCPIntegrationAdapter,
        )

        # 验证:确认导入的是正确版本(有 BuiltinFilesystemServer)
        assert hasattr(BuiltinFilesystemServer, 'SERVER_NAME'), \
            f"❌ 加载了错误的 mcp_client 版本!路径: {__import__('mcp_client').__file__}"

        # 1. 创建适配器(同步,无需 await)
        adapter = MCPIntegrationAdapter()
        import asyncio
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(adapter.initialize_builtin_servers())
        finally:
            loop.close()

        # 2. 将适配器挂载到 agent(后续 async 操作可用)
        agent._mcp_adapter = adapter

        # 3. 同步注册所有内置工具到 command_system
        mcp_commands = adapter.register_commands_to_agent(type(agent))

        for cmd_name, handler in mcp_commands.items():
            real_name = cmd_name.replace('mcp_', '')
            if real_name not in agent.command_system.commands:
                agent.command_system.register_command(real_name, handler)
                registered += 1

        if registered > 0:
            total_tools = len(adapter.client._tool_cache)
            print(f"  🔌 MCP 内置服务已激活: {registered} 个工具 (共 {total_tools} 个可用)")

    except ImportError as e:
        print(f"  ⚠️  MCP 模块导入失败: {e}")
    except Exception as e:
        print(f"  ⚠️  MCP 同步激活异常: {e}")

    return registered


def activate_auto_memory_sync(agent):
    try:
        # 同样确保加载 week6 版本(避免模块缓存冲突)
        week6_path = str(WEEK6_DIR)

        # 清除 auto_memory 缓存
        for mod_name in list(sys.modules.keys()):
            if mod_name == 'auto_memory' or mod_name.startswith('auto_memory.'):
                del sys.modules[mod_name]

        # 确保 week6 路径优先
        if week6_path in sys.path:
            sys.path.remove(week6_path)
        sys.path.insert(0, week6_path)

        from auto_memory import AutoMemorySystem

        if hasattr(agent, '_auto_memory') and agent._auto_memory is not None:
            return True

        agent_name = getattr(agent, 'name', 'agent').lower().replace(' ', '-')
        
        # 使用临时目录避免 ~/.openclaw 只读文件系统问题
        import tempfile
        fallback_dir = Path(tempfile.gettempdir()) / f'clawx-memory-{agent_name}'
        fallback_dir.mkdir(parents=True, exist_ok=True)
        os.environ['OPENCLAW_DATA_DIR'] = str(fallback_dir)
        
        # 实例化 AutoMemorySystem（它内部会读取 OPENCLAWDATA_DIR）
        agent._auto_memory = AutoMemorySystem(agent_name=agent_name)
        print(f"  🧠 自动记忆系统已就绪: {agent_name} (storage={fallback_dir})")
        return True

    except ImportError as e:
        print(f"  ⚠️  记忆模块导入失败: {e}")
        return False
    except Exception as e:
        print(f"  ⚠️  记忆初始化异常: {e}")
        return False


def apply_auto_config_to_agent(agent):
    """
    兼容旧接口的包装函数

    如果 agent 已有 _mcp_adapter 则报告状态,否则执行同步激活。
    """
    if hasattr(agent, '_mcp_adapter') and agent._mcp_adapter is not None:
        try:
            adapter = agent._mcp_adapter
            if hasattr(adapter, 'client') and hasattr(adapter.client, '_tool_cache'):
                total = len(adapter.client._tool_cache)
                if total > 0:
                    print(f"🔌 MCP 内置服务已激活: {total} 个工具可用")
                else:
                    print("i️  MCP 适配器就绪,等待服务器连接")
        except Exception:
            pass
        return

    activate_builtin_mcp_sync(agent)


def get_builtin_server_info() -> Dict[str, int]:
    """获取内置服务器信息"""
    info = {}
    try:
        sys.path.insert(0, str(WEEK6_DIR))
        from mcp_client import BuiltinFilesystemServer, BuiltinGitHubServer
        info['filesystem'] = len(BuiltinFilesystemServer.TOOLS)
        info['github'] = len(BuiltinGitHubServer.TOOLS)
        info['total'] = info['filesystem'] + info['github']
    except ImportError:
        info['error'] = 'mcp_client module not found'
    return info


def get_full_system_inventory() -> Dict[str, Any]:
    """获取完整系统清单"""
    inventory = {
        'builtin_mcp': get_builtin_server_info(),
        'modules': {},
        'paths': {}
    }

    modules_to_check = [
        ('mcp_client', WEEK6_DIR / 'mcp_client.py'),
        ('auto_memory', WEEK6_DIR / 'auto_memory.py'),
        ('concurrency_safety', Path(__file__).parent / 'concurrency_safety.py'),
    ]

    for name, path in modules_to_check:
        inventory['modules'][name] = {
            'exists': path.exists(),
            'lines': len(path.read_text().splitlines()) if path.exists() else 0
        }

    return inventory
