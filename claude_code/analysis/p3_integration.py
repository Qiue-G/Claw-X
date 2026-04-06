#!/usr/bin/env python3
"""
P3 集成补丁 - 将 MCP 和流式响应集成到主系统
"""

import os

def patch_intelligent_query_engine():
    """为 IntelligentQueryEngine 添加 MCP 支持"""
    patch_code = '''
        # 在 __init__ 中添加
        self.mcp_integration = MCPIntegration(self)
        
        # 注册配置中的 MCP 服务器
        mcp_servers = self.config_manager.get('mcp.servers', [])
        for server in mcp_servers:
            if server.get('enabled', False):
                name = server['name']
                url = server['url']
                print(f"🔌 正在连接 MCP 服务器: {name}")
                self.mcp_integration.register_server(name, url)
        
        # 在 _register_tools 中添加 MCP 工具注册
        def _register_mcp_tools(self):
            """注册 MCP 工具到工具框架"""
            if hasattr(self, 'mcp_integration'):
                mcp_tools = self.mcp_integration.get_available_tools()
                for tool_info in mcp_tools:
                    # 包装为可调用工具
                    def make_mcp_executor(full_name, integration):
                        def executor(parameters, context):
                            return integration.call_mcp_tool(full_name, parameters)
                        return executor
                    
                    self.tool_framework.register_tool(
                        tool_info['name'],
                        make_mcp_executor(tool_info['name'], self.mcp_integration),
                        description=tool_info['description']
                    )
        
        # 添加到 _register_tools 调用
    '''
    return patch_code

def patch_tool_framework():
    """增强工具框架支持流式执行"""
    patch_code = '''
        # 在 EnhancedToolFramework 添加流式支持
        def register_streaming_tool(self, tool_name, tool_class, description=""):
            """注册支持流式执行的工具"""
            # 检查工具是否有 stream_execute 方法
            tool_instance = tool_class() if isinstance(tool_class, type) else tool_class
            if hasattr(tool_instance, 'stream_execute'):
                # 流式工具
                def streaming_wrapper(parameters, context):
                    return {
                        'type': 'streaming',
                        'generator': tool_instance.stream_execute(parameters, context)
                    }
                self.register_tool(tool_name, streaming_wrapper, description)
            else:
                # 普通工具
                self.register_tool(tool_name, tool_class, description)
    '''
    return patch_code

def patch_config():
    """更新配置文件"""
    config_additions = '''
mcp:
  enabled: true
  servers:
    - name: "local"
      url: "http://localhost:8080"
      enabled: false  # 按需启用
    - name: "remote"
      url: "https://mcp.example.com"
      enabled: false

streaming:
  enabled: true
  chunk_size: 100  # 字符
'''
    return config_additions

def create_streaming_demo():
    """创建流式响应演示工具"""
    demo_code = '''#!/usr/bin/env python3
"""
流式响应演示工具
展示如何实现支持流式执行的工具
"""

import time
import sys

class StreamDemoTool:
    """演示流式工具"""
    
    def stream_execute(self, parameters, context):
        """流式执行方法"""
        text = parameters.get('text', 'Hello World')
        delay = parameters.get('delay', 0.1)
        
        # 逐字输出
        for i, char in enumerate(text):
            yield {
                'chunk': char,
                'index': i,
                'done': i == len(text) - 1
            }
            time.sleep(delay)
    
    def execute(self, parameters, context):
        """普通执行方法（兼容）"""
        return {'result': parameters.get('text', 'Hello World')}

# 测试
if __name__ == "__main__":
    tool = StreamDemoTool()
    
    print("🔄 流式输出测试:")
    for chunk in tool.stream_execute({'text': 'Hello Streaming World!', 'delay': 0.05}, {}):
        if chunk['done']:
            print("\n✅ 完成")
        else:
            print(chunk['chunk'], end='', flush=True)
'''
    return demo_code

def main():
    print("🚀 P3 集成补丁")
    print("="*50)
    
    base_path = "/home/qiu/Git -project/claw-x/claude_code/analysis"
    
    # 1. 创建 MCP 客户端
    print("\n1️⃣ 创建 MCP 客户端: mcp_client.py")
    with open(f"{base_path}/mcp_client.py", 'w') as f:
        f.write(open(f"{base_path}/mcp_client.py").read() if os.path.exists(f"{base_path}/mcp_client.py") else "")
    
    # 2. 创建流式演示工具
    print("2️⃣ 创建流式演示工具: stream_demo.py")
    demo_path = f"{base_path}/stream_demo.py"
    with open(demo_path, 'w') as f:
        f.write(create_streaming_demo())
    os.chmod(demo_path, 0o755)
    
    # 3. 更新配置文件
    print("3️⃣ 更新配置文件: config/system_config.yaml")
    config_path = f"{base_path}/config/system_config.yaml"
    if os.path.exists(config_path):
        with open(config_path, 'a') as f:
            f.write('\n' + patch_config())
        print(f"   已添加 mcp 和 streaming 配置")
    
    # 4. 生成集成代码片段
    print("\n📝 集成步骤：")
    print("   1. 在 clawx_integration.py 顶部导入:")
    print("      from mcp_client import MCPIntegration")
    print("   2. 在 IntelligentQueryEngine.__init__ 中添加:")
    print("      self.mcp_integration = MCPIntegration(self)")
    print("   3. 在 _register_tools 中添加 MCP 工具注册")
    print("   4. 测试 MCP: python3 test_mcp_integration.py")
    
    print("\n✅ P3 基础架构已创建")
    print("📋 下一步：手动集成到主系统，然后运行测试")

if __name__ == "__main__":
    main()
