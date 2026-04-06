"""---
name: http_client
version: "1.0.0"
description: HTTP 请求工具（GET/POST/PUT/DELETE，支持 JSON 和表单）
author: ClawX Team
tags: ['network', 'http', 'request']
commands: ["http_client"]
---"""

"""
http_client - HTTP 请求工具
"""

def http_client_command(args: dict = None, context=None):
    import subprocess
    import shlex
    import json
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    method = 'GET'
    url = None
    headers = {}
    data = None
    json_data = None
    timeout = 30
    
    i = 0
    while i < len(parts):
        if parts[i] == '--method' and i + 1 < len(parts):
            method = parts[i + 1].upper()
            i += 2
        elif parts[i] == '--url' and i + 1 < len(parts):
            url = parts[i + 1]
            i += 2
        elif parts[i] == '--header' and i + 1 < len(parts):
            hdr = parts[i + 1]
            if ':' in hdr:
                key, val = hdr.split(':', 1)
                headers[key.strip()] = val.strip()
            i += 2
        elif parts[i] == '--data' and i + 1 < len(parts):
            data = parts[i + 1]
            i += 2
        elif parts[i] == '--json' and i + 1 < len(parts):
            try:
                json_data = json.loads(parts[i + 1])
            except:
                return {"error": "JSON 格式错误"}
            i += 2
        elif parts[i] == '--timeout' and i + 1 < len(parts):
            try:
                timeout = int(parts[i + 1])
            except:
                timeout = 30
            i += 2
        else:
            i += 1
    
    if not url:
        return {"error": "必须指定 --url 参数"}
    
    # 优先使用 curl
    try:
        curl_cmd = ['curl', '-s', '-X', method, url, '--max-time', str(timeout)]
        for k, v in headers.items():
            curl_cmd.extend(['-H', f'{k}: {v}'])
        if json_data:
            curl_cmd.extend(['-H', 'Content-Type: application/json'])
            curl_cmd.extend(['-d', json.dumps(json_data)])
        elif data:
            curl_cmd.extend(['-d', data])
        
        result = subprocess.run(curl_cmd, capture_output=True, text=True, timeout=timeout+5)
        output = result.stdout
        
        status_code = 200 if result.returncode == 0 else 0
        return {
            "success": result.returncode == 0,
            "status_code": status_code,
            "headers": {},  # 简化
            "body": output[:2000]
        }
    except FileNotFoundError:
        # curl 不可用，回退到 urllib
        try:
            import urllib.request
            import urllib.error
            
            req = urllib.request.Request(url, method=method)
            for k, v in headers.items():
                req.add_header(k, v)
            if json_data:
                req.data = json.dumps(json_data).encode('utf-8')
                req.add_header('Content-Type', 'application/json')
            elif data:
                req.data = data.encode('utf-8')
            
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode('utf-8', errors='replace')[:2000]
                return {
                    "success": True,
                    "status_code": resp.status,
                    "headers": dict(resp.headers),
                    "body": body
                }
        except Exception as e:
            return {"error": f"urllib 请求失败: {str(e)}"}
    except Exception as e:
        return {"error": f"curl 执行失败: {str(e)}"}
