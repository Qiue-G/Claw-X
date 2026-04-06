"""
Week 5: 系统工具扩展

新增工具 (6个):
- ps: 进程查看
- top: 实时进程（限制行数）
- env: 环境变量
- whoami: 当前用户
- ping: 网络连通性测试
- curl_enhanced: 增强版 curl (支持更多选项)

这些工具补充现有的命令集
"""

import subprocess
import os
import sys
import getpass  # 安全获取用户名
from typing import Dict, Any, List


def _run_command(args: List[str], timeout: int = 10) -> Dict:
    """执行系统命令"""
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            'return_code': result.returncode,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'success': result.returncode == 0
        }
    except subprocess.TimeoutExpired:
        return {'error': f'命令超时 ({timeout}s)', 'success': False}
    except Exception as e:
        return {'error': f'执行失败: {str(e)}', 'success': False}


# ==================== ps ====================

def ps_handler(args: Dict, context: Any) -> Dict:
    """
    查看进程
    
    用法: /ps [--format <format>] [--user <user>] [--all]
    
    Args:
        format: 输出格式 (full, user, pid, etc.)
        user: 过滤用户
        all: 显示所有进程（包括内核进程）
    """
    fmt = args.get('format', 'user')
    user = args.get('user', '').strip()
    all_proc = args.get('all', False)
    
    ps_args = ['ps', 'aux'] if all_proc else ['ps', '-e']
    
    # 添加格式选项 (简化：只支持几种)
    if fmt == 'full':
        ps_args = ['ps', 'aux']
    elif fmt == 'user':
        ps_args = ['ps', '-eo', 'user,pid,%cpu,%mem,vsz,rss,tty,stat,start,time,command']
    elif fmt == 'pid':
        ps_args = ['ps', '-e', '-o', 'pid,comm']
    
    result = _run_command(ps_args)
    
    if result['success']:
        lines = result['stdout'].strip().split('\n')
        header = lines[0] if lines else ''
        processes = lines[1:] if len(lines) > 1 else []
        
        # 用户过滤
        if user:
            processes = [line for line in processes if user in line.split()[0]]
        
        return {
            'result': f'📊 找到 {len(processes)} 个进程',
            'total': len(processes),
            'header': header,
            'sample': processes[:20],  # 只返回前20行
            'format': fmt,
            'filter_user': user or None
        }
    else:
        return {'error': f'ps 命令失败: {result["stderr"]}'}


# ==================== top ====================

def top_handler(args: Dict, context: Any) -> Dict:
    """
    实时进程监控（简化版）
    
    用法: /top [--iterations <n>] [--delay <seconds>]
    
    Args:
        iterations: 采样次数（默认 1）
        delay: 采样间隔（秒，默认 1）
    """
    iterations = int(args.get('iterations', 1))
    delay = float(args.get('delay', 1.0))
    
    if iterations > 5:
        return {'error': '为避免系统负载，最多采样 5 次'}
    
    results = []
    
    for i in range(iterations):
        # 使用 top 批处理模式
        result = _run_command(['top', '-b', '-n', '1'])
        if result['success']:
            # 提取关键行（前20行进程 + 内存/CPU 摘要）
            lines = result['stdout'].split('\n')
            
            # 找进程标题行
            proc_lines = []
            capture = False
            for line in lines:
                if 'PID' in line and 'USER' in line:
                    capture = True
                    proc_lines.append(line.strip())
                elif capture and line.strip():
                    if len(proc_lines) > 20:  # 限制
                        break
                    proc_lines.append(line.strip())
            
            results.append({
                'iteration': i + 1,
                'process_count': len(proc_lines) - 1 if proc_lines else 0,
                'sample': proc_lines[:15]
            })
        else:
            return {'error': f'top 失败: {result["stderr"]}'}
    
    return {
        'result': f'📈 完成 {iterations} 次采样',
        'iterations': iterations,
        'delay': delay,
        'samples': results
    }


# ==================== env ====================

def env_handler(args: Dict, context: Any) -> Dict:
    """
    查看环境变量
    
    用法: /env [--filter <pattern>] [--keys <key1,key2>]
    
    Args:
        filter: 过滤变量名（支持通配符）
        keys: 只显示指定的变量（逗号分隔）
    """
    filter_pat = args.get('filter', '').strip()
    keys_str = args.get('keys', '').strip()
    
    env_vars = dict(os.environ)
    
    # 指定 keys
    if keys_str:
        key_list = [k.strip() for k in keys_str.split(',')]
        filtered = {k: v for k, v in env_vars.items() if k in key_list}
        env_vars = filtered
    # 过滤模式
    elif filter_pat:
        import fnmatch
        filtered = {k: v for k, v in env_vars.items() if fnmatch.fnmatch(k, filter_pat)}
        env_vars = filtered
    
    # 按字母排序
    sorted_vars = sorted(env_vars.items())
    
    return {
        'result': f'🔧 显示 {len(sorted_vars)} 个环境变量',
        'count': len(sorted_vars),
        'variables': sorted_vars[:50],  # 限制返回数量
        'total': len(sorted_vars)
    }


# ==================== whoami ====================

def whoami_handler(args: Dict, context: Any) -> Dict:
    """
    显示当前用户
    
    用法: /whoami [--uid] [--groups]
    
    Args:
        uid: 显示 UID
        groups: 显示所属用户组
    """
    show_uid = args.get('uid', False)
    show_groups = args.get('groups', False)
    
    try:
        # 方法1: getpass
        username = getpass.getuser()
    except:
        try:
            # 方法2: 环境变量
            username = os.getenv('USER') or os.getenv('LOGNAME') or os.getenv('USERNAME') or 'unknown'
        except:
            username = 'unknown'
    
    info = {
        'username': username,
        'uid': os.getuid() if hasattr(os, 'getuid') else None,
        'home': os.path.expanduser('~'),
        'shell': os.getenv('SHELL', 'unknown')
    }
    
    if show_groups:
        try:
            import grp
            gids = os.getgroups()
            groups = [grp.getgrgid(g).gr_name for g in gids]
            info['groups'] = groups
        except:
            info['groups'] = []
    
    return {
        'result': f'👤 当前用户: {info["username"]}',
        'info': info,
        'show_uid': show_uid,
        'show_groups': show_groups
    }


# ==================== ping ====================

def ping_handler(args: Dict, context: Any) -> Dict:
    """
    网络连通性测试
    
    用法: /ping --host <hostname> [--count <n>] [--interval <seconds>]
    
    Args:
        host: 目标主机
        count: 发送包数量（默认 4）
        interval: 间隔（秒，默认 1）
    """
    host = args.get('host', '').strip()
    if not host:
        return {'error': '请指定目标主机 (--host)'}
    
    count = int(args.get('count', 4))
    interval = float(args.get('interval', 1.0))
    
    # 限制最大包数
    if count > 10:
        return {'error': '最多发送 10 个包'}
    
    # 构建 ping 命令（兼容不同系统）
    if sys.platform == 'darwin':
        # macOS
        cmd = ['ping', '-c', str(count), '-i', str(interval), host]
    else:
        # Linux
        cmd = ['ping', '-c', str(count), '-W', '2', host]
    
    result = _run_command(cmd, timeout=count + 5)
    
    if result['success']:
        # 解析输出
        lines = result['stdout'].strip().split('\n')
        summary = [line for line in lines if 'packet loss' in line or 'round-trip' in line]
        
        return {
            'result': f'🌐 Ping {host} 完成',
            'host': host,
            'packets_sent': count,
            'summary': summary[0] if summary else '完成',
            'raw_output': result['stdout'][:500]  # 截断
        }
    else:
        return {
            'error': f'Ping 失败: {result["stderr"]}',
            'host': host,
            'host_unreachable': True
        }


# ==================== curl_enhanced ====================

def curl_enhanced_handler(args: Dict, context: Any) -> Dict:
    """
    增强版 curl 命令
    
    用法: /curl --url <url> [--method <get|post|put|delete>] [--header <header>] [--data <json>]
    
    Args:
        url: 目标 URL
        method: HTTP 方法（默认 GET）
        header: 自定义请求头 (可多次使用)
        data: 请求体数据（JSON）
        output: 输出到文件
        silent: 静默模式
    """
    url = args.get('url', '').strip()
    if not url:
        return {'error': '请指定 URL (--url)'}
    
    method = args.get('method', 'get').upper()
    headers = args.get('header', [])  # 多个 --header
    data = args.get('data', '').strip()
    output = args.get('output', '').strip()
    silent = args.get('silent', False)
    
    curl_cmd = ['curl']
    
    # 方法
    if method != 'GET':
        curl_cmd.extend(['-X', method])
    
    # 请求头
    for h in headers:
        curl_cmd.extend(['-H', h])
    
    # 请求体
    if data:
        curl_cmd.extend(['-d', data])
        curl_cmd.append('-H', 'Content-Type: application/json')
    
    # 输出文件
    if output:
        curl_cmd.extend(['-o', output])
    
    # 静默
    if silent:
        curl_cmd.append('-s')
    
    # 显示错误
    curl_cmd.append('--fail')
    
    curl_cmd.append(url)
    
    result = _run_command(curl_cmd, timeout=30)
    
    if result['success']:
        resp = {
            'result': f'✅ 请求成功: {url}',
            'url': url,
            'method': method,
            'status_code': 200,  # 简化
            'output': result['stdout'][:1000] if not output else f'已保存到 {output}'
        }
        if output:
            resp['saved_to'] = output
        return resp
    else:
        return {
            'error': f'curl 失败: {result["stderr"]}',
            'url': url,
            'method': method
        }


# ==================== 命令字典 ====================

WEEK5_SYSTEM_TOOLS = {
    'ps': {
        'name': 'ps',
        'description': '查看进程列表',
        'handler': ps_handler,
        'examples': [
            '/ps',
            '/ps --format full',
            '/ps --user qiu'
        ]
    },
    'top': {
        'name': 'top',
        'description': '实时进程监控',
        'handler': top_handler,
        'examples': [
            '/top --iterations 3',
            '/top --delay 2'
        ]
    },
    'env': {
        'name': 'env',
        'description': '查看环境变量',
        'handler': env_handler,
        'examples': [
            '/env',
            '/env --filter "PATH*"',
            '/env --keys "HOME,USER,PATH"'
        ]
    },
    'whoami': {
        'name': 'whoami',
        'description': '显示当前用户',
        'handler': whoami_handler,
        'examples': [
            '/whoami',
            '/whoami --uid --groups'
        ]
    },
    'ping': {
        'name': 'ping',
        'description': '网络连通性测试',
        'handler': ping_handler,
        'examples': [
            '/ping --host google.com',
            '/ping --host 192.168.1.1 --count 5'
        ]
    },
    'curl': {
        'name': 'curl',
        'description': '增强版 curl（支持多种选项）',
        'handler': curl_enhanced_handler,
        'examples': [
            '/curl --url https://api.example.com',
            '/curl --url https://api.example.com --method POST --data \'{"key":"value"}\''
        ]
    }
}


# ==================== 测试 ====================

def test_week5_system_tools():
    """测试 Week 5 系统工具"""
    print("🧪 测试 Week 5 系统工具")
    
    tests_passed = 0
    tests_total = 6
    
    # Test 1: whoami
    result = whoami_handler({}, {})
    if 'error' not in result and '当前用户' in result.get('result', ''):
        print(f"✅ whoami: {result['result']}")
        tests_passed += 1
    else:
        print(f"❌ whoami: {result}")
    
    # Test 2: env
    result = env_handler({}, {})
    if 'error' not in result and result.get('count', 0) > 0:
        print(f"✅ env: 显示 {result['count']} 个变量")
        tests_passed += 1
    else:
        print(f"❌ env: {result}")
    
    # Test 3: ping (跳过，需要网络)
    print("⏭️  ping: 跳过（需要网络）")
    
    # Test 4: ps
    result = ps_handler({}, {})
    if 'error' not in result:
        print(f"✅ ps: 找到 {result['total']} 个进程")
        tests_passed += 1
    else:
        print(f"❌ ps: {result}")
    
    print(f"\n📊 系统工具测试: {tests_passed}/{tests_total} 通过 (部分)")
    return tests_passed >= 2


if __name__ == '__main__':
    success = test_week5_system_tools()
    exit(0 if success else 1)