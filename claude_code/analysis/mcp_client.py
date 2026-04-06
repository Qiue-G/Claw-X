#!/usr/bin/env python3
"""
MCP (Model Context Protocol) 客户端实现
支持与 MCP 服务器通信，发现和调用工具
"""

import json
import requests
from typing import Dict, List, Any, Optional


class MCPClient:
    """MCP 协议客户端"""
    
    def __init__(self, server_url: str, name: str = "ClawX"):
        self.server_url = server_url.rstrip('/')
        self.name = name
        self.session = requests.Session()
        self.tools = {}
        self.connected = False
    
    def connect(self) -> bool:
        """连接到 MCP 服务器"""
        try:
            # MCP 初始化请求
            init_payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "tools": {}
                    },
                    "clientInfo": {
                        "name": self.name,
                        "version": "1.0.0"
                    }
                }
            }
            
            response = self.session.post(
                f"{self.server_url}/mcp",
                json=init_payload,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'result' in result:
                    print(f"✅ MCP 连接成功: {self.server_url}")
                    self.connected = True
                    return True
            
            print(f"❌ MCP 连接失败: {response.status_code}")
            return False
            
        except Exception as e:
            print(f"❌ MCP 连接异常: {str(e)}")
            return False
    
    def list_tools(self) -> List[Dict]:
        """获取工具列表"""
        if not self.connected:
            return []
        
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list",
                "params": {}
            }
            
            response = self.session.post(
                f"{self.server_url}/mcp",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                tools = result.get('result', {}).get('tools', [])
                # 转换为内部格式
                self.tools = {tool['name']: tool for tool in tools}
                return tools
            
            return []
            
        except Exception as e:
            print(f"❌ 获取工具列表失败: {str(e)}")
            return []
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict:
        """调用工具"""
        if tool_name not in self.tools:
            return {'error': f'工具不存在: {tool_name}'}
        
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }
            
            response = self.session.post(
                f"{self.server_url}/mcp",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'result' in result:
                    return result['result']
                elif 'error' in result:
                    return {'error': result['error'].get('message', 'Unknown error')}
            
            return {'error': f'HTTP {response.status_code}'}
            
        except requests.Timeout:
            return {'error': '工具执行超时'}
        except Exception as e:
            return {'error': f'调用失败: {str(e)}'}
    
    def disconnect(self):
        """断开连接"""
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 999,
                "method": "close"
            }
            self.session.post(f"{self.server_url}/mcp", json=payload, timeout=1)
        except:
            pass
        self.connected = False


class MCPIntegration:
    """MCP 集成管理器"""
    
    def __init__(self, query_engine):
        self.query_engine = query_engine
        self.clients: Dict[str, MCPClient] = {}
        self.registered_tools: Dict[str, Dict] = {}
    
    def register_server(self, name: str, url: str) -> bool:
        """注册 MCP 服务器"""
        print(f"\n🔌 注册 MCP 服务器: {name} ({url})")
        
        client = MCPClient(url, name=f"ClawX-{name}")
        if client.connect():
            self.clients[name] = client
            
            # 获取并注册工具
            tools = client.list_tools()
            for tool in tools:
                tool_name = f"mcp:{name}:{tool['name']}"
                self.registered_tools[tool_name] = {
                    'mcp_server': name,
                    'mcp_tool': tool['name'],
                    'description': tool.get('description', ''),
                    'original': tool
                }
                print(f"  ✅ 注册工具: {tool_name}")
            
            print(f"  共注册 {len(tools)} 个工具")
            return True
        
        return False
    
    def call_mcp_tool(self, full_tool_name: str, parameters: Dict) -> Dict:
        """调用 MCP 工具"""
        if full_tool_name not in self.registered_tools:
            return {'error': f'未注册的MCP工具: {full_tool_name}'}
        
        info = self.registered_tools[full_tool_name]
        server_name = info['mcp_server']
        tool_name = info['mcp_tool']
        
        if server_name not in self.clients:
            return {'error': f'MCP服务器未连接: {server_name}'}
        
        client = self.clients[server_name]
        result = client.call_tool(tool_name, parameters)
        
        # 添加元数据
        result['_mcp'] = {
            'server': server_name,
            'tool': tool_name,
            'fallback': False
        }
        
        return result
    
    def get_available_tools(self) -> List[Dict]:
        """获取所有可用工具（包括MCP）"""
        tools = []
        for full_name, info in self.registered_tools.items():
            tools.append({
                'name': full_name,
                'description': info['description'],
                'type': 'mcp'
            })
        return tools
    
    def shutdown(self):
        """关闭所有连接"""
        for client in self.clients.values():
            client.disconnect()
        print("🔌 MCP 连接已关闭")


# 使用示例
if __name__ == "__main__":
    # 创建集成实例
    class DummyQueryEngine:
        pass
    
    mcp = MCPIntegration(DummyQueryEngine())
    
    # 注册服务器（示例）
    # mcp.register_server("local", "http://localhost:8080")
    
    # 查看工具
    # tools = mcp.get_available_tools()
    # print(tools)
