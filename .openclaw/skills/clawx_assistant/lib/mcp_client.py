"""
Week 6: MCP 客户端 MVP

基于 Claude Code 的 MCP (Model Context Protocol) 实现
参考: cc-haha/src/services/mcp/client.ts

核心功能:
1. Stdio 传输协议支持
2. 动态工具发现和调用
3. 内置 Filesystem/GitHub 服务
4. 资源和提示词管理
5. 多服务器连接管理

设计原则:
- 纯 Python 实现（无需 TypeScript SDK）
- 简化但完整的功能集
- 易于扩展新服务器
"""

import asyncio
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import time
import os


# ==================== 数据模型 ====================

class TransportType(Enum):
    """传输类型"""
    STDIO = 'stdio'
    SSE = 'sse'
    HTTP = 'http'


class MCPServerStatus(Enum):
    """服务器状态"""
    DISCONNECTED = 'disconnected'
    CONNECTING = 'connecting'
    CONNECTED = 'connected'
    ERROR = 'error'
    NEEDS_AUTH = 'needs_auth'


@dataclass
class MCPTool:
    """MCP 工具定义"""
    name: str
    description: str
    input_schema: Dict[str, Any]
    server_name: str
    
    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'description': self.description,
            'input_schema': self.input_schema,
            'server': self.server_name
        }


@dataclass
class MCPResource:
    """MCP 资源定义"""
    uri: str
    name: str
    description: str = ''
    mime_type: str = 'text/plain'


@dataclass
class MCPServerConfig:
    """MCP 服务器配置"""
    name: str
    transport: TransportType
    command: str = ''           # stdio 模式的命令
    args: List[str] = field(default_factory=list)
    url: str = ''               # SSE/HTTP 模式的 URL
    env: Dict[str, str] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class MCPServerConnection:
    """MCP 服务器连接状态"""
    config: MCPServerConfig
    status: MCPServerStatus = MCPServerStatus.DISCONNECTED
    tools: List[MCPTool] = field(default_factory=list)
    resources: List[MCPResource] = field(default_factory=list)
    error: Optional[str] = None
    last_connected: Optional[float] = None
    
    def get_tool_names(self) -> List[str]:
        return [t.name for t in self.tools]


# ==================== JSON-RPC 实现 ====================

class JSONRPCError(Exception):
    """JSON-RPC 错误"""
    def __init__(self, code: int, message: str, data: Any = None):
        self.code = code
        self.message = message
        self.data = data
        super().__init__(f"RPC Error {code}: {message}")


class JSONRPCClient:
    """JSON-RPC 2.0 客户端基类"""
    
    def __init__(self):
        self.request_id = 0
        self._pending_requests: Dict[int, asyncio.Future] = {}
    
    def _next_id(self) -> int:
        self.request_id += 1
        return self.request_id
    
    async def _send_request(self, method: str, params: Any = None) -> Any:
        """发送 JSON-RPC 请求"""
        raise NotImplementedError("Subclasses must implement _send_request")
    
    async def call(self, method: str, params: Any = None) -> Any:
        """调用远程方法"""
        result = await self._send_request(method, params)
        if 'error' in result:
            error = result['error']
            raise JSONRPCError(error.get('code', -1), error.get('message', 'Unknown error'))
        return result.get('result')


# ==================== Stdio 传输 ====================

class StdioTransport(JSONRPCClient):
    """Stdio 传输实现（子进程通信）"""
    
    def __init__(self, command: str, args: List[str] = None, env: Dict[str, str] = None):
        super().__init__()
        self.command = command
        self.args = args or []
        self.env = env or {}
        self.process: Optional[subprocess.Popen] = None
        self._response_queue = asyncio.Queue()
        self._running = False
    
    async def start(self):
        """启动子进程"""
        if self._running:
            return
        
        # 合并环境变量
        full_env = {**os.environ, **self.env}
        
        # 启动进程
        self.process = subprocess.Popen(
            [self.command] + self.args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=full_env,
            text=False,  # 使用二进制模式处理 JSON-RPC
            bufsize=0
        )
        
        self._running = True
        # 启动响应读取任务
        asyncio.create_task(self._read_responses())
    
    async def stop(self):
        """停止子进程"""
        self._running = False
        if self.process:
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except:
                self.process.kill()
                self.process.wait()
            self.process = None
    
    async def _send_request(self, method: str, params: Any = None) -> Any:
        """发送请求并等待响应"""
        request_id = self._next_id()
        request = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            **({"params": params} if params else {})
        }
        
        # 创建 Future 等待响应
        future = asyncio.Future()
        self._pending_requests[request_id] = future
        
        try:
            # 发送请求
            message = json.dumps(request).encode('utf-8') + b'\n'
            self.process.stdin.write(message)
            await self.process.stdin.drain()
            
            # 等待响应（带超时）
            result = await asyncio.wait_for(future, timeout=30.0)
            return result
        except asyncio.TimeoutError:
            del self._pending_requests[request_id]
            raise JSONRPCError(-1, f"Request timeout: {method}")
        finally:
            self._pending_requests.pop(request_id, None)
    
    async def _read_responses(self):
        """读取进程输出中的响应"""
        buffer = b''
        
        while self._running and self.process and self.process.stdout:
            try:
                chunk = self.process.stdout.read(4096)
                if not chunk:
                    break
                
                buffer += chunk
                
                # 尝试解析完整的 JSON 行
                while b'\n' in buffer:
                    line, buffer = buffer.split(b'\n', 1)
                    if line.strip():
                        try:
                            response = json.loads(line.decode('utf-8'))
                            req_id = response.get('id')
                            if req_id and req_id in self._pending_requests:
                                future = self._pending_requests.pop(req_id)
                                if not future.done():
                                    future.set_result(response)
                        except json.JSONDecodeError:
                            continue
                            
            except Exception as e:
                print(f"[StdioTransport] Read error: {e}")
                break


# ==================== MCP 客户端核心 ====================

class MCPClient:
    """
    MCP 客户端 - 核心类
    
    用法示例:
        client = MCPClient()
        
        # 连接服务器
        await client.connect_server(MCPServerConfig(
            name='filesystem',
            transport=TransportType.STDIO,
            command='npx',
            args=['-y', '@modelcontextprotocol/server-filesystem', '/tmp']
        ))
        
        # 列出工具
        tools = await client.list_tools('filesystem')
        
        # 调用工具
        result = await client.call_tool('filesystem', 'read_file', {'path': '/tmp/test.txt'})
    """
    
    def __init__(self, max_concurrent: int = 5):
        """
        初始化 MCP 客户端
        
        Args:
            max_concurrent: 最大并发调用数
        """
        self.servers: Dict[str, MCPServerConnection] = {}
        self.max_concurrent = max_concurrent
        self._tool_cache: Dict[str, MCPTool] = {}  # tool_name → Tool
        self._semaphore = asyncio.Semaphore(max_concurrent)
    
    async def connect_server(self, config: MCPServerConfig) -> bool:
        """
        连接到 MCP 服务器
        
        Args:
            config: 服务器配置
            
        Returns:
            是否连接成功
        """
        if config.name in self.servers:
            await self.disconnect_server(config.name)
        
        connection = MCPServerConnection(config=config, status=MCPServerStatus.CONNECTING)
        self.servers[config.name] = connection
        
        try:
            if config.transport == TransportType.STDIO:
                transport = StdioTransport(
                    command=config.command,
                    args=config.args,
                    env=config.env
                )
                await transport.start()
                
                # 存储传输对象（用于后续调用）
                connection._transport = transport
                
                # 初始化连接
                await transport.call('initialize', {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "clawx-mcp-client",
                        "version": "1.0.0"
                    }
                })
                
                # 发送 initialized 通知
                await transport._send_notification("notifications/initialized")
                
                # 发现工具
                tools_result = await transport.call("tools/list", {})
                connection.tools = [
                    MCPTool(
                        name=t['name'],
                        description=t.get('description', ''),
                        input_schema=t.get('inputSchema', {}),
                        server_name=config.name
                    )
                    for t in tools_result.get('tools', [])
                ]
                
                # 发现资源
                try:
                    resources_result = await transport.call("resources/list", {})
                    connection.resources = [
                        MCPResource(
                            uri=r['uri'],
                            name=r.get('name', r['uri']),
                            description=r.get('description', ''),
                            mime_type=r.get('mimeType', 'text/plain')
                        )
                        for r in resources_result.get('resources', [])
                    ]
                except:
                    pass  # 资源列表是可选的
                
                connection.status = MCPServerStatus.CONNECTED
                connection.last_connected = time.time()
                
                # 更新工具缓存
                for tool in connection.tools:
                    self._tool_cache[f"{config.name}__{tool.name}"] = tool
                
                print(f"✅ MCP 服务器已连接: {config.name} ({len(connection.tools)} 个工具)")
                return True
                
            elif config.transport == TransportType.SSE:
                # TODO: 实现 SSE 传输
                connection.error = "SSE 传输暂未实现"
                connection.status = MCPServerStatus.ERROR
                return False
                
            else:
                connection.error = f"不支持的传输类型: {config.transport}"
                connection.status = MCPServerStatus.ERROR
                return False
                
        except Exception as e:
            connection.error = str(e)
            connection.status = MCPServerStatus.ERROR
            print(f"❌ MCP 服务器连接失败: {config.name} - {e}")
            return False
    
    async def disconnect_server(self, server_name: str):
        """断开服务器连接"""
        if server_name not in self.servers:
            return
        
        connection = self.servers[server_name]
        
        if hasattr(connection, '_transport') and connection._transport:
            await connection._transport.stop()
        
        # 清理缓存
        for key in list(self._tool_cache.keys()):
            if key.startswith(f"{server_name}__"):
                del self._tool_cache[key]
        
        connection.status = MCPServerStatus.DISCONNECTED
        connection.tools = []
        connection.resources = []
        del self.servers[server_name]
    
    async def list_tools(self, server_name: str = None) -> List[MCPTool]:
        """
        列出可用工具
        
        Args:
            server_name: 服务器名称（None 表示所有服务器）
            
        Returns:
            工具列表
        """
        if server_name:
            if server_name in self.servers:
                return self.servers[server_name].tools
            return []
        else:
            tools = []
            for conn in self.servers.values():
                tools.extend(conn.tools)
            return tools
    
    async def list_all_tools_flat(self) -> Dict[str, MCPTool]:
        """返回所有工具的扁平字典 {full_name: Tool}"""
        return dict(self._tool_cache)
    
    async def call_tool(self, server_name: str, tool_name: str, arguments: Dict[str, Any]) -> Dict:
        """
        调用 MCP 工具
        
        Args:
            server_name: 服务器名称
            tool_name: 工具名称
            arguments: 工具参数
            
        Returns:
            工具执行结果
        """
        if server_name not in self.servers:
            return {'error': f'服务器未连接: {server_name}', 'success': False}
        
        connection = self.servers[server_name]
        
        if connection.status != MCPServerStatus.CONNECTED:
            return {
                'error': f'服务器状态异常: {connection.status.value}',
                'success': False,
                'details': connection.error
            }
        
        if not hasattr(connection, '_transport'):
            return {'error': '传输层未初始化', 'success': False}
        
        async with self._semaphore:
            try:
                result = await connection._transport.call("tools/call", {
                    "name": tool_name,
                    "arguments": arguments
                })
                
                # 处理结果格式
                content = result.get('content', [])
                is_error = result.get('isError', False)
                
                text_content = []
                for item in content:
                    if isinstance(item, dict):
                        if item.get('type') == 'text':
                            text_content.append(item['text'])
                        elif item.get('type') == 'image':
                            text_content.append('[Image data]')
                        else:
                            text_content.append(json.dumps(item, ensure_ascii=False))
                    else:
                        text_content.append(str(item))
                
                return {
                    'success': not is_error,
                    'content': '\n'.join(text_content),
                    'raw_content': content,
                    'server': server_name,
                    'tool': tool_name
                }
                
            except JSONRPCError as e:
                return {
                    'error': f'RPC 错误: {e.message}',
                    'success': False,
                    'code': e.code
                }
            except Exception as e:
                return {
                    'error': f'执行失败: {str(e)}',
                    'success': False
                }
    
    async def read_resource(self, server_name: str, uri: str) -> Dict:
        """
        读取资源
        
        Args:
            server_name: 服务器名称
            uri: 资源 URI
            
        Returns:
            资源内容
        """
        if server_name not in self.servers:
            return {'error': f'服务器未连接: {server_name}'}
        
        connection = self.servers[server_name]
        
        if not hasattr(connection, '_transport'):
            return {'error': '传输层未初始化'}
        
        try:
            result = await connection._transport.call("resources/read", {"uri": uri})
            
            contents = result.get('contents', [])
            text_parts = []
            for c in contents:
                if isinstance(c, dict) and c.get('text'):
                    text_parts.append(c['text'])
            
            return {
                'success': True,
                'content': '\n'.join(text_parts),
                'uri': uri,
                'mime_type': c.get('mimeType', 'text/plain') if contents else 'text/plain'
            }
            
        except Exception as e:
            return {'error': str(e), 'success': False}
    
    def get_server_status(self, server_name: str) -> Optional[MCPServerStatus]:
        """获取服务器状态"""
        if server_name in self.servers:
            return self.servers[server_name].status
        return None
    
    def get_all_servers_status(self) -> Dict[str, Dict]:
        """获取所有服务器状态"""
        status = {}
        for name, conn in self.servers.items():
            status[name] = {
                'status': conn.status.value,
                'tools_count': len(conn.tools),
                'resources_count': len(conn.resources),
                'error': conn.error,
                'last_connected': conn.last_connected
            }
        return status
    
    async def disconnect_all(self):
        """断开所有服务器"""
        for name in list(self.servers.keys()):
            await self.disconnect_server(name)
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect_all()


# ==================== 内置服务模拟器 ====================

class BuiltinFilesystemServer:
    """
    内置 Filesystem MCP 服务器（模拟）
    
    提供本地文件系统操作能力，无需启动外部进程
    """
    
    SERVER_NAME = 'builtin-filesystem'
    
    TOOLS = [
        MCPTool(
            name='read_file',
            description='读取文件内容',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '文件路径'}
                },
                'required': ['path']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='write_file',
            description='写入文件',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '文件路径'},
                    'content': {'type': 'string', 'description': '文件内容'}
                },
                'required': ['path', 'content']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='list_directory',
            description='列出目录内容',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '目录路径'}
                },
                'required': ['path']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='search_files',
            description='搜索文件（支持通配符）',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '搜索路径'},
                    'pattern': {'type': 'string', 'description': '文件名模式'},
                    'exclude_patterns': {
                        'type': 'array',
                        'items': {'type': 'string'},
                        'description': '排除模式'
                    }
                },
                'required': ['path', 'pattern']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='get_file_info',
            description='获取文件信息（大小、类型、修改时间）',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '文件路径'}
                },
                'required': ['path']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='move_file',
            description='移动/重命名文件',
            input_schema={
                'type': 'object',
                'properties': {
                    'source': {'type': 'string', 'description': '源路径'},
                    'destination': {'type': 'string', 'description': '目标路径'}
                },
                'required': ['source', 'destination']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='create_directory',
            description='创建目录',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '目录路径'},
                    'recursive': {'type': 'boolean', 'description': '递归创建'}
                },
                'required': ['path']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='directory_tree',
            description='获取目录树结构',
            input_schema={
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': '根目录路径'},
                    'depth': {'type': 'integer', 'description': '最大深度'}
                },
                'required': ['path']
            },
            server_name=SERVER_NAME
        )
    ]
    
    @classmethod
    def execute_tool(cls, tool_name: str, arguments: Dict[str, Any]) -> Dict:
        """执行内置文件系统工具"""
        from pathlib import Path
        import glob as glob_module
        
        try:
            if tool_name == 'read_file':
                path = Path(arguments['path'])
                if not path.exists():
                    return {'success': False, 'error': f'文件不存在: {arguments["path"]}'}
                content = path.read_text(encoding='utf-8')
                return {
                    'success': True,
                    'content': [{'type': 'text', 'text': content}],
                    'size': len(content)
                }
            
            elif tool_name == 'write_file':
                path = Path(arguments['path'])
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(arguments['content'], encoding='utf-8')
                return {'success': True, 'message': f'文件已写入: {arguments["path"]}'}
            
            elif tool_name == 'list_directory':
                path = Path(arguments['path'])
                if not path.exists():
                    return {'success': False, 'error': f'目录不存在: {arguments["path"]}'}
                items = []
                for item in path.iterdir():
                    items.append({
                        'name': item.name,
                        'is_dir': item.is_dir(),
                        'size': item.stat().st_size if item.is_file() else None
                    })
                return {
                    'success': True,
                    'items': items,
                    'count': len(items)
                }
            
            elif tool_name == 'search_files':
                search_path = Path(arguments['path'])
                pattern = arguments['pattern']
                exclude = arguments.get('exclude_patterns', [])
                
                results = []
                for match in search_path.rglob(pattern):
                    # 检查排除模式
                    excluded = any(str(match).startswith(ex) or ex in str(match) for ex in exclude)
                    if not excluded:
                        results.append({
                            'path': str(match),
                            'is_dir': match.is_dir(),
                            'size': match.stat().st_size if match.is_file() else 0
                        })
                
                return {
                    'success': True,
                    'results': results[:100],  # 限制数量
                    'total': len(results)
                }
            
            elif tool_name == 'get_file_info':
                path = Path(arguments['path'])
                stat = path.stat()
                import datetime
                return {
                    'success': True,
                    'info': {
                        'path': str(path),
                        'size': stat.st_size,
                        'is_dir': path.is_dir(),
                        'is_file': path.is_file(),
                        'modified': datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'created': datetime.datetime.fromtimestamp(stat.st_ctime).isoformat()
                    }
                }
            
            elif tool_name == 'move_file':
                src = Path(arguments['source'])
                dst = Path(arguments['destination'])
                src.rename(dst)
                return {'success': True, 'message': f'已移动到: {arguments["destination"]}'}
            
            elif tool_name == 'create_directory':
                path = Path(arguments['path'])
                recursive = arguments.get('recursive', False)
                path.mkdir(parents=recursive, exist_ok=True)
                return {'success': True, 'message': f'目录已创建: {arguments["path"]}'}
            
            elif tool_name == 'directory_tree':
                path = Path(arguments['path'])
                max_depth = arguments.get('depth', 3)
                
                def build_tree(p, depth=0):
                    if depth >= max_depth:
                        return {'name': p.name, 'is_dir': True, 'children': []}
                    
                    children = []
                    try:
                        for child in sorted(p.iterdir())[:50]:  # 限制每层数量
                            if child.is_dir():
                                children.append(build_tree(child, depth + 1))
                            else:
                                children.append({
                                    'name': child.name,
                                    'is_dir': False,
                                    'size': child.stat().st_size
                                })
                    except PermissionError:
                        pass
                    
                    return {'name': p.name, 'is_dir': p.is_dir(), 'children': children}
                
                tree = build_tree(path)
                return {'success': True, 'tree': tree}
            
            else:
                return {'success': False, 'error': f'未知工具: {tool_name}'}
                
        except PermissionError:
            return {'success': False, 'error': '权限不足'}
        except Exception as e:
            return {'success': False, 'error': str(e)}


class BuiltinGitHubServer:
    """
    内置 GitHub MCP 服务器（模拟）
    
    提供 GitHub API 操作能力
    注意：需要 GITHUB_TOKEN 环境变量或配置
    """
    
    SERVER_NAME = 'builtin-github'
    
    TOOLS = [
        MCPTool(
            name='search_repositories',
            description='搜索 GitHub 仓库',
            input_schema={
                'type': 'object',
                'properties': {
                    'query': {'type': 'string', 'description': '搜索关键词'},
                    'limit': {'type': 'integer', 'description': '结果数量限制'}
                },
                'required': ['query']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='get_repository',
            description='获取仓库详情',
            input_schema={
                'type': 'object',
                'properties': {
                    'owner': {'type': 'string', 'description': '仓库所有者'},
                    'repo': {'type': 'string', 'description': '仓库名称'}
                },
                'required': ['owner', 'repo']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='search_code',
            description='在代码中搜索',
            input_schema={
                'type': 'object',
                'properties': {
                    'query': {'type': 'string', 'description': '搜索查询'},
                    'language': {'type': 'string', 'description': '编程语言过滤'}
                },
                'required': ['query']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='get_file_contents',
            description='获取仓库文件内容',
            input_schema={
                'type': 'object',
                'properties': {
                    'owner': {'type': 'string'},
                    'repo': {'type': 'string'},
                    'path': {'type': 'string', 'description': '文件路径'},
                    'branch': {'type': 'string', 'description': '分支名'}
                },
                'required': ['owner', 'repo', 'path']
            },
            server_name=SERVER_NAME
        ),
        MCPTool(
            name='list_issues',
            description='列出 Issues',
            input_schema={
                'type': 'object',
                'properties': {
                    'owner': {'type': 'string'},
                    'repo': {'type': 'string'},
                    'state': {'type': 'string', 'enum': ['open', 'closed', 'all']},
                    'limit': {'type': 'integer'}
                },
                'required': ['owner', 'repo']
            },
            server_name=SERVER_NAME
        )
    ]
    
    @classmethod
    def execute_tool(cls, tool_name: str, arguments: Dict[str, Any]) -> Dict:
        """执行 GitHub 工具（需要 requests 或 urllib）"""
        token = os.environ.get('GITHUB_TOKEN', '')
        
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'ClawX-MCP-Client/1.0'
        }
        if token:
            headers['Authorization'] = f'token {token}'
        
        base_url = 'https://api.github.com'
        
        try:
            import urllib.request
            import urllib.error
            import json as json_module
            
            def github_api(url):
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    return json_module.loads(resp.read().decode())
            
            if tool_name == 'search_repositories':
                query = arguments['query']
                limit = arguments.get('limit', 10)
                url = f'{base_url}/search/repositories?q={urllib.request.quote(query)}&per_page={limit}'
                data = github_api(url)
                repos = []
                for item in data.get('items', []):
                    repos.append({
                        'name': item['full_name'],
                        'description': item.get('description', ''),
                        'stars': item.get('stargazers_count', 0),
                        'url': item['html_url'],
                        'language': item.get('language'),
                        'updated_at': item.get('updated_at')
                    })
                return {'success': True, 'repositories': repos, 'total': data.get('total_count', 0)}
            
            elif tool_name == 'get_repository':
                owner, repo = arguments['owner'], arguments['repo']
                url = f'{base_url}/repos/{owner}/{repo}'
                data = github_api(url)
                return {
                    'success': True,
                    'repository': {
                        'name': data['full_name'],
                        'description': data.get('description', ''),
                        'stars': data.get('stargazers_count', 0),
                        'forks': data.get('forks_count', 0),
                        'language': data.get('language'),
                        'license': data.get('license', {}).get('name') if data.get('license') else None,
                        'topics': data.get('topics', []),
                        'created_at': data.get('created_at'),
                        'updated_at': data.get('updated_at')
                    }
                }
            
            elif tool_name == 'search_code':
                query = arguments['query']
                language = arguments.get('language', '')
                q = query + (f' language:{language}' if language else '')
                url = f'{base_url}/search/code?q={urllib.request.quote(q)}&per_page=10'
                data = github_api(url)
                results = []
                for item in data.get('items', [])[:10]:
                    results.append({
                        'repository': item['repository']['full_name'],
                        'path': item['path'],
                        'url': item['html_url'],
                        'matches': [m.get('text', '') for m in item.get('text_matches', [])[:3]]
                    })
                return {'success': True, 'results': results, 'total': data.get('total_count', 0)}
            
            elif tool_name == 'get_file_contents':
                owner, repo = arguments['owner'], arguments['repo']
                path = arguments['path']
                branch = arguments.get('branch', 'main')
                url = f'{base_url}/repos/{owner}/{repo}/contents/{path}?ref={branch}'
                data = github_api(url)
                
                import base64
                if data.get('encoding') == 'base64' and data.get('content'):
                    content = base64.b64decode(data['content']).decode('utf-8')
                else:
                    content = data.get('content', '')
                
                return {
                    'success': True,
                    'content': [{'type': 'text', 'text': content}],
                    'path': path,
                    'sha': data.get('sha'),
                    'size': len(content)
                }
            
            elif tool_name == 'list_issues':
                owner, repo = arguments['owner'], arguments['repo']
                state = arguments.get('state', 'open')
                limit = arguments.get('limit', 20)
                url = f'{base_url}/repos/{owner}/{repo}/issues?state={state}&per_page={limit}'
                data = github_api(url)
                issues = []
                for issue in data:
                    issues.append({
                        'number': issue['number'],
                        'title': issue['title'],
                        'state': issue['state'],
                        'user': issue['user']['login'],
                        'created_at': issue['created_at'],
                        'labels': [l['name'] for l in issue.get('labels', [])],
                        'url': issue['html_url']
                    })
                return {'success': True, 'issues': issues, 'total': len(issues)}
            
            else:
                return {'success': False, 'error': f'未知工具: {tool_name}'}
                
        except ImportError:
            return {'success': False, 'error': '需要安装 requests 库或使用标准库 urllib'}
        except urllib.error.HTTPError as e:
            if e.code == 401:
                return {'success': False, 'error': '认证失败，请检查 GITHUB_TOKEN'}
            elif e.code == 404:
                return {'success': False, 'error': '资源不存在'}
            else:
                return {'success': False, 'error': f'HTTP {e.code}: {e.reason}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}


# ==================== 集成适配器 ====================

class MCPIntegrationAdapter:
    """
    MCP 集成适配器 - 将 MCP 功能集成到 ClawX AI 系统
    
    自动注册内置服务和外部服务器提供的工具
    """
    
    def __init__(self):
        self.client = MCPClient()
        self.builtin_servers = {
            BuiltinFilesystemServer.SERVER_NAME: BuiltinFilesystemServer,
            BuiltinGitHubServer.SERVER_NAME: BuiltinGitHubServer
        }
        self._registered_commands: Dict[str, Callable] = {}
    
    async def initialize_builtin_servers(self):
        """初始化内置服务器（不需要实际连接）"""
        for server_name, server_class in self.builtin_servers.items():
            # 创建虚拟连接
            connection = MCPServerConnection(
                config=MCPServerConfig(
                    name=server_name,
                    transport=TransportType.STDIO
                ),
                status=MCPServerStatus.CONNECTED,
                tools=server_class.TOOLS
            )
            connection.last_connected = time.time()
            self.client.servers[server_name] = connection
            
            # 注册工具到缓存
            for tool in server_class.TOOLS:
                self.client._tool_cache[f"{server_name}__{tool.name}"] = tool
            
            print(f"✅ 内置服务就绪: {server_name} ({len(server_class.TOOLS)} 个工具)")
    
    async def connect_external_server(self, config: MCPServerConfig) -> bool:
        """连接外部 MCP 服务器"""
        return await self.client.connect_server(config)
    
    def register_commands_to_agent(self, agent_class):
        """
        将 MCP 工具注册为 Agent 命令
        
        Args:
            agent_class: Agent 类（EnhancedSuXiao 或 EnhancedYunisi）
        """
        all_tools = self.client._tool_cache
        
        registered = 0
        for full_name, tool in all_tools.items():
            cmd_name = f"mcp_{full_name.replace('-', '_').replace('__', '_')}"
            
            # 创建命令处理器
            handler = self._create_mcp_command_handler(tool)
            
            self._registered_commands[cmd_name] = handler
            registered += 1
        
        print(f"✅ 已准备注册 {registered} 个 MCP 命令")
        return self._registered_commands
    
    def _create_mcp_command_handler(self, tool: MCPTool) -> Callable:
        """创建 MCP 命令处理器"""
        async def handler(args, context):
            server_name = tool.server_name
            tool_name = tool.name
            arguments = args or {}
            
            # 检查是否为内置服务
            if server_name in self.builtin_servers:
                server_class = self.builtin_servers[server_name]
                result = server_class.execute_tool(tool_name, arguments)
                return result
            else:
                # 外部服务器
                result = await self.client.call_tool(server_name, tool_name, arguments)
                return result
        
        handler.__doc__ = f"MCP [{tool.server_name}] {tool.description}"
        handler.__name__ = f"mcp_{tool.server_name}_{tool.name}"
        
        return handler
    
    async def execute_mcp_tool(self, full_tool_name: str, arguments: Dict = None) -> Dict:
        """
        执行 MCP 工具（便捷方法）
        
        Args:
            full_tool_name: 完整工具名 (server__tool_name)
            arguments: 参数字典
            
        Returns:
            执行结果
        """
        if '__' not in full_tool_name:
            return {'error': f'无效的工具名格式: {full_tool_name}', 'success': False}
        
        parts = full_tool_name.split('__', 1)
        server_name = parts[0]
        tool_name = parts[1]
        
        if server_name in self.builtin_servers:
            server_class = self.builtin_servers[server_name]
            return server_class.execute_tool(tool_name, arguments or {})
        else:
            return await self.client.call_tool(server_name, tool_name, arguments or {})
    
    def get_available_tools_summary(self) -> Dict:
        """获取可用工具摘要"""
        summary = {
            'total_tools': len(self.client._tool_cache),
            'servers': {},
            'builtin': list(self.builtin_servers.keys()),
            'external': []
        }
        
        for name, conn in self.client.servers.items():
            is_builtin = name in self.builtin_servers
            info = {
                'status': conn.status.value,
                'tools_count': len(conn.tools),
                'tool_names': [t.name for t in conn.tools[:5]] + (['...'] if len(conn.tools) > 5 else [])
            }
            
            if is_builtin:
                summary['servers'][name] = info
            else:
                summary['external'].append({name: info})
        
        return summary
    
    async def shutdown(self):
        """关闭所有连接"""
        await self.client.disconnect_all()


# ==================== 快速启动函数 ====================

async def create_mcp_adapter() -> MCPIntegrationAdapter:
    """
    创建并初始化 MCP 适配器（推荐入口）
    
    用法:
        adapter = await create_mcp_adapter()
        result = await adapter.execute_mcp_tool('builtin-filesystem__read_file', {'path': '/etc/hostname'})
        await adapter.shutdown()
    """
    adapter = MCPIntegrationAdapter()
    await adapter.initialize_builtin_servers()
    return adapter


if __name__ == '__main__':
    async def main():
        print("=" * 60)
        print("Week 6: MCP 客户端测试")
        print("=" * 60)
        
        adapter = await create_mcp_adapter()
        
        # 显示工具摘要
        print("\n📋 可用工具:")
        summary = adapter.get_available_tools_summary()
        print(f"   总计: {summary['total_tools']} 个工具")
        print(f"   内置服务: {summary['builtin']}")
        for server, info in summary['servers'].items():
            print(f"\n   🖥️  {server}:")
            print(f"      状态: {info['status']}")
            print(f"      工具数: {info['tools_count']}")
            print(f"      示例: {info['tool_names'][:3]}")
        
        # 测试内置文件系统服务
        print("\n\n🧪 测试内置 Filesystem 服务:")
        result = await adapter.execute_mcp_tool('builtin-filesystem__read_file', {'path': '/etc/hostname'})
        print(f"   读取 /etc/hostname: {result}")
        
        result = await adapter.execute_mcp_tool('builtin-filesystem__list_directory', {'path': '/home'})
        print(f"   列出 /home: {result.get('count', 0)} 项")
        
        result = await adapter.execute_mcp_tool('builtin-filesystem__get_file_info', {'path': '/etc/passwd'})
        print(f"   文件信息: {result.get('info', {}).get('size')} bytes")
        
        # 测试 GitHub 服务（如果设置了 Token）
        if os.environ.get('GITHUB_TOKEN'):
            print("\n\n🧪 测试内置 GitHub 服务:")
            result = await adapter.execute_mcp_tool('builtin-github__search_repositories', 
                                                     {'query': 'claude code', 'limit': 3})
            print(f"   搜索结果: {result.get('total', 0)} 个仓库")
        else:
            print("\n\n⚠️  跳过 GitHub 测试 (未设置 GITHUB_TOKEN)")
        
        await adapter.shutdown()
        print("\n✅ 测试完成!")
    
    asyncio.run(main())
