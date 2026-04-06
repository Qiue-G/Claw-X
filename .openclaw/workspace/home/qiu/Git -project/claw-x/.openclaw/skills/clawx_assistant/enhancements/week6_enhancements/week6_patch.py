"""
Week 6 集成补丁 - 将 MCP、工具扩展和记忆系统集成到主程序

用法:
    from week6_enhancements.week6_patch import apply_week6_patch
    apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)
"""

import sys
from pathlib import Path
from typing import Dict, Any, List


def apply_week6_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    应用 Week 6 补丁到 Agent 类
    
    功能:
    1. 注册 7 个新命令 (Docker/网络/TAR/进程)
    2. 集成 MCP 客户端（内置服务）
    3. 启用自动记忆系统
    4. 添加上下文注入功能
    
    Args:
        EnhancedSuXiao_class: 苏晓类
        EnhancedYunisi_class: 尤妮丝类
    """
    
    print("=" * 60)
    print(" 应用 Week 6 补丁")
    print(" MCP + 工具扩展 + 自动记忆")
    print("=" * 60)
    
    # ==================== 1. 导入 Week 6 模块 ====================
    
    try:
        from week6_enhancements.week6_additional_tools import WEEK6_ADDITIONAL_TOOLS
        print(f"✅ 已加载 {len(WEEK6_ADDITIONAL_TOOLS)} 个新工具")
    except ImportError as e:
        print(f"⚠️  工具扩展模块加载失败: {e}")
        WEEK6_ADDITIONAL_TOOLS = {}
    
    try:
        from lib.mcp_client import (
            create_mcp_adapter,
            BuiltinFilesystemServer,
            BuiltinGitHubServer
        )
        print("✅ 已加载 MCP 客户端")
    except ImportError as e:
        print(f"⚠️  MCP 模块加载失败: {e}")
        create_mcp_adapter = None
    
    try:
        from enhancements.week6_enhancements.auto_memory import AutoMemorySystem
        print("✅ 已加载自动记忆系统")
    except ImportError as e:
        print(f"⚠️  记忆系统加载失败: {e}")
        AutoMemorySystem = None
    
    # ==================== 2. 注册新命令 ====================
    
    def _register_week6_commands(agent_class):
        """注册 Week 6 新命令"""
        
        # 保存原始的 __init__
        original_init = agent_class.__init__
        
        def patched_init(self, *args, **kwargs):
            # 先调用原始 __init__
            original_init(self, *args, **kwargs)
            
            # 确保 command_system 存在
            if not hasattr(self, 'command_system'):
                print(f"  ⚠️  {agent_class.__name__} 没有 command_system，跳过注册")
                return
            
            # 注册 Week 6 命令
            count = 0
            for cmd_name, cmd_info in WEEK6_ADDITIONAL_TOOLS.items():
                if cmd_name not in self.command_system.commands:
                    # 使用 register_command 方法（符合主程序规范）
                    self.command_system.register_command(cmd_name, cmd_info['handler'])
                    count += 1
            
            if count > 0:
                print(f"  ✅ {agent_class.__name__}: 注册了 {count} 个 Week 6 命令")
            
            # 注意：不返回任何值（__init__ 必须返回 None）
        
        agent_class.__init__ = patched_init
        
        # 返回工具总数（用于日志）
        return len(WEEK6_ADDITIONAL_TOOLS)
    
    su_count = _register_week6_commands(EnhancedSuXiao_class)
    yun_count = _register_week6_commands(EnhancedYunisi_class)
    print(f"✅ 命令注册完成: 苏晓 +{su_count}, 尤妮丝 +{yun_count}")
    
    # ==================== 3. 集成 MCP 客户端 ====================
    
    async def _init_mcp_client(self):
        """初始化 MCP 客户端（添加为实例方法）"""
        if not hasattr(self, '_mcp_adapter'):
            try:
                self._mcp_adapter = await create_mcp_adapter()
                
                # 注册 MCP 命令处理器
                mcp_commands = self._mcp_adapter.register_commands_to_agent(type(self))
                
                # 确保 command_system 存在
                if hasattr(self, 'command_system'):
                    # 将 MCP 命令添加到 command_system
                    for cmd_name, handler in mcp_commands.items():
                        # 去除 mcp_ 前缀
                        real_name = cmd_name.replace('mcp_', '')
                        if real_name not in self.command_system.commands:
                            self.command_system.register_command(real_name, handler)
                    
                    print(f"🔌 MCP 集成完成: {len(mcp_commands)} 个工具可用")
                else:
                    print("⚠️  没有 command_system，MCP 工具将无法使用")
                
            except Exception as e:
                print(f"⚠️  MCP 初始化失败: {e}")
                self._mcp_adapter = None
    
    # 绑定方法到两个类
    EnhancedSuXiao_class._init_mcp_client = _init_mcp_client
    EnhancedYunisi_class._init_mcp_client = _init_mcp_client
    
    # ==================== 4. 集成记忆系统 ====================
    
    def _init_auto_memory(self):
        """初始化自动记忆系统"""
        if AutoMemorySystem and not hasattr(self, '_auto_memory'):
            agent_name = getattr(self, 'name', 'agent').lower().replace(' ', '-')
            self._auto_memory = AutoMemorySystem(agent_name=agent_name)
            print(f"🧠 记忆系统就绪: {agent_name}")
    
    EnhancedSuXiao_class._init_auto_memory = _init_auto_memory
    EnhancedYunisi_class._init_auto_memory = _init_auto_memory
    
    # ==================== 5. 增强 process_command 方法 ====================
    
    original_process_su = None
    original_process_yun = None
    
    if hasattr(EnhancedSuXiao_class, 'process_command'):
        original_process_su = EnhancedSuXiao_class.process_command
    
    if hasattr(EnhancedYunisi_class, 'process_command'):
        original_process_yun = EnhancedYunisi_class.process_command
    
    async def _enhanced_process_command(self, command_str: str) -> str:
        """增强的命令处理（带记忆触发）"""
        
        # 初始化子系统（延迟加载）
        if not hasattr(self, '_mcp_adapter'):
            await self._init_mcp_client()
        if not hasattr(self, '_auto_memory'):
            self._init_auto_memory()
        
        # 执行原始命令处理
        original_process = original_process_su if self.name == "苏晓" else original_process_yun
        
        if original_process:
            result = await original_process(self, command_str)
        else:
            result = f"未知命令: {command_str}"
        
        # 触发记忆记录
        if hasattr(self, '_auto_memory') and self._auto_memory:
            new_memories = self._auto_memory.on_interaction(
                query=command_str[:200],
                response=result[:500] if isinstance(result, str) else str(result)[:500],
                metadata={'agent_name': getattr(self, 'name', 'unknown')}
            )
            
            if new_memories:
                memory_info = f"\n💡 记录了 {len(new_memories)} 条经验"
                if isinstance(result, str):
                    result += memory_info
        
        return result
    
    EnhancedSuXiao_class.process_command = _enhanced_process_command
    EnhancedYunisi_class.process_command = _enhanced_process_command
    
    # ==================== 6. 添加便捷方法 ====================
    
    async def call_mcp_tool(self, tool_name: str, args: Dict = None) -> Dict:
        """调用 MCP 工具（便捷方法）"""
        if not hasattr(self, '_mcp_adapter') or not self._mcp_adapter:
            return {'error': 'MCP 未初始化', 'success': False}
        
        return await self._mcp_adapter.execute_mcp_tool(tool_name, args or {})
    
    EnhancedSuXiao_class.call_mcp_tool = call_mcp_tool
    EnhancedYunisi_class.call_mcp_tool = call_mcp_tool
    
    def get_relevant_memories(self, query: str, max_items: int = 10) -> List[Dict]:
        """获取相关记忆（便捷方法）"""
        if not hasattr(self, '_auto_memory') or not self._auto_memory:
            return []
        
        return self._auto_memory.get_relevant_memories(query, max_items)
    
    EnhancedSuXiao_class.get_relevant_memories = get_relevant_memories
    EnhancedYunisi_class.get_relevant_memories = get_relevant_memories
    
    def inject_context(self, current_query: str) -> str:
        """注入相关记忆到上下文"""
        if not hasattr(self, '_auto_memory') or not self._auto_memory:
            return ""

        try:
            memories = self._auto_memory.inject_relevant_memories(current_query, max_items=5)
        except Exception:
            return ""

        if not memories:
            return ""

        lines = ["\n[相关记忆]"]
        for mem in memories:
            content = mem.get('content', '') if isinstance(mem, dict) else str(mem)
            if content:
                lines.append(f"- {content}")
        return "\n".join(lines)
    
    EnhancedSuXiao_class.inject_context = inject_context
    EnhancedYunisi_class.inject_context = inject_context
    
    # ==================== 7. 统计信息方法 ====================
    
    def get_system_status(self) -> Dict:
        """获取完整系统状态"""
        status = {
            'agent_name': getattr(self, 'name', 'unknown'),
            'version': 'week6-enhanced',
            'commands_count': len(getattr(self, 'commands', {})),
        }
        
        if hasattr(self, '_mcp_adapter') and self._mcp_adapter:
            status['mcp'] = self._mcp_adapter.get_available_tools_summary()
        
        if hasattr(self, '_auto_memory') and self._auto_memory:
            status['memory'] = self._auto_memory.get_stats()
        
        return status
    
    EnhancedSuXiao_class.get_system_status = get_system_status
    EnhancedYunisi_class.get_system_status = get_system_status
    
    # ==================== 完成 ====================
    
    print("\n✅ Week 6 补丁应用完成!")
    print("\n  📋 新增能力:")
    print("    🔌 MCP 协议支持 (13+ 内置工具)")
    print("    🔧 7 个新系统命令")
    print("    🧠 自动记忆与学习")
    print("    💉 上下文智能注入")
    print("    📸 会话快照恢复")
    print("\n  🎯 总命令数: ~50+")
    print("=" * 60)


# ==================== 快速启动脚本 ====================

async def quick_start():
    """快速启动增强版 AI 助手"""
    
    # 导入基础类
    sys.path.insert(0, str(Path(__file__).parent.parent / 'claude_code' / 'analysis'))
    
    try:
        from clawx_integration import EnhancedSuXiao, EnhancedYunisi
        
        # 应用补丁
        apply_week6_patch(EnhancedSuXiao, EnhancedYunisi)
        
        # 创建实例
        su_xiao = EnhancedSuXiao()
        yun_ni_si = EnhancedYunisi()
        
        # 初始化子系统
        await su_xiao._init_mcp_client()
        su_xiao._init_auto_memory()
        
        await yun_ni_si._init_mcp_client()
        yun_ni_si._init_auto_memory()
        
        # 显示状态
        print("\n🚀 系统就绪!")
        print(f"\n   苏晓状态:")
        status = su_xiao.get_system_status()
        print(f"      命令数: {status['commands_count']}")
        if 'mcp' in status:
            print(f"      MCP 工具: {status['mcp']['total_tools']}")
        if 'memory' in status:
            print(f"      记忆数: {status['memory']['total_memories']}")
        
        print(f"\n   尤妮丝状态:")
        status = yun_ni_si.get_system_status()
        print(f"      命令数: {status['commands_count']}")
        
        return su_xiao, yun_ni_si
        
    except ImportError as e:
        print(f"❌ 无法导入基础类: {e}")
        print("请确保 clawx_integration.py 在正确位置")
        return None, None


if __name__ == '__main__':
    import asyncio
    asyncio.run(quick_start())
