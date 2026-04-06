"""---
name: websocket_test
version: "1.0.0"
description: WebSocket 连接测试（发送/接收/监听）
author: ClawX Team
tags: ['network', 'websocket', 'test']
commands: ["websocket_test"]
---"""

"""
websocket_test - WebSocket 连接测试
"""

def websocket_test_command(args: dict = None, context=None):
    import subprocess
    import shlex
    import socket
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    host = None
    port = None
    path = '/'
    message = None
    listen_mode = False
    timeout = 30
    
    i = 0
    while i < len(parts):
        if parts[i] == '--host' and i + 1 < len(parts):
            host = parts[i + 1]
            i += 2
        elif parts[i] == '--port' and i + 1 < len(parts):
            try:
                port = int(parts[i + 1])
            except:
                port = 80
            i += 2
        elif parts[i] == '--path' and i + 1 < len(parts):
            path = parts[i + 1]
            i += 2
        elif parts[i] == '--message' and i + 1 < len(parts):
            message = parts[i + 1]
            i += 2
        elif parts[i] == '--listen':
            listen_mode = True
            i += 1
        elif parts[i] == '--timeout' and i + 1 < len(parts):
            try:
                timeout = int(parts[i + 1])
            except:
                timeout = 30
            i += 2
        else:
            i += 1
    
    if listen_mode:
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(('0.0.0.0', port or 8765))
            server.listen(1)
            server.settimeout(timeout)
            return {
                "success": True,
                "output": f"WebSocket 监听模式启动（端口 {port or 8765}）\n注意：此为简化实现，仅演示端口绑定"
            }
        except Exception as e:
            return {"error": f"监听失败: {str(e)}"}
    
    if not host or not port:
        return {"error": "必须指定 --host 和 --port 参数"}
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))
        
        try:
            ws_cmd = ['websocat', f'ws://{host}:{port}{path}']
            if message:
                ws_cmd.extend(['-m', message])
            result = subprocess.run(ws_cmd, capture_output=True, text=True, timeout=timeout)
            return {
                "success": True,
                "output": result.stdout[:2000],
                "error": result.stderr[:500] if result.stderr else None
            }
        except FileNotFoundError:
            sock.sendall(b'Simple test\n')
            response = sock.recv(1024)
            sock.close()
            return {
                "success": True,
                "output": f"TCP 连接成功\n接收: {response.decode('utf-8', errors='replace')[:500]}\n(注：非完整 WebSocket 协议，建议安装 websocat)",
                "warning": "仅 TCP 测试"
            }
    except Exception as e:
        return {"error": f"连接失败: {str(e)}"}
