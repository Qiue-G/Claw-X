"""
Week 6: 工具数量扩展 (43 → 50+)

新增工具 (7个):
- Docker 操作 (2): docker_ps, docker_logs
- 网络工具 (2): nslookup, netstat
- 文本处理 (1): xargs_handler
- 压缩解压 (1): tar_handler
- 进程管理 (1): kill_handler

目标: 总命令数达到 50+
"""

import subprocess
import shutil
import tarfile
import gzip
import zipfile
from pathlib import Path
from typing import Dict, Any, List


def _run_cmd(args: List[str], timeout: int = 15) -> Dict:
    """执行系统命令的辅助函数"""
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            'return_code': result.returncode,
            'stdout': result.stdout.strip(),
            'stderr': result.stderr.strip(),
            'success': result.returncode == 0
        }
    except FileNotFoundError:
        return {'error': f'命令未找到: {args[0]}', 'success': False}
    except subprocess.TimeoutExpired:
        return {'error': f'命令超时 ({timeout}s)', 'success': False}
    except Exception as e:
        return {'error': str(e), 'success': False}


# ==================== Docker 工具 ====================

def docker_ps_handler(args: Dict, context: Any) -> Dict:
    """
    列出 Docker 容器
    
    用法: /docker_ps [--all] [--format <format>]
    
    Args:
        all: 显示所有容器（包括停止的）
        format: 输出格式
    """
    if not shutil.which('docker'):
        return {'error': 'Docker 未安装或不在 PATH 中'}
    
    show_all = args.get('all', False)
    fmt = args.get('format', 'table')
    
    cmd = ['docker', 'ps']
    if show_all:
        cmd.append('-a')
    if fmt and fmt != 'table':
        cmd.extend(['--format', fmt])
    
    result = _run_cmd(cmd)
    
    if result['success']:
        lines = result['stdout'].split('\n')
        containers = []
        for line in lines[1:]:  # 跳过表头
            if line.strip():
                parts = line.split()
                if len(parts) >= 7:
                    containers.append({
                        'container_id': parts[0][:12],
                        'image': parts[1],
                        'status': parts[-2] if len(parts) > 2 else '',
                        'ports': parts[-1] if len(parts) > 3 else ''
                    })
        
        return {
            'result': f'🐳 找到 {len(containers)} 个容器',
            'containers': containers[:20],
            'total': len(containers),
            'raw_output': result['stdout'][:2000]
        }
    else:
        return {'error': f'Docker 命令失败: {result["stderr"]}'}


def docker_logs_handler(args: Dict, context: Any) -> Dict:
    """
    查看 Docker 容器日志
    
    用法: /docker_logs --container <id_or_name> [--tail <n>] [--follow]
    
    Args:
        container: 容器 ID 或名称
        tail: 显示最后 N 行
        follow: 是否跟踪日志
    """
    if not shutil.which('docker'):
        return {'error': 'Docker 未安装'}
    
    container = args.get('container', '')
    tail = args.get('tail', 50)
    follow = args.get('follow', False)
    
    if not container:
        return {'error': '请指定容器 (--container)'}
    
    cmd = ['docker', 'logs', '--tail', str(tail)]
    if follow:
        cmd.append('-f')
    cmd.append(container)
    
    # 如果是 follow 模式，使用较短超时或异步
    timeout = None if follow else 10
    
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        if follow:
            lines = []
            import time
            start = time.time()
            while time.time() - start < 5:  # 最多读取5秒
                line = proc.stdout.readline()
                if line:
                    lines.append(line.rstrip())
                else:
                    time.sleep(0.1)
                    if proc.poll() is not None:
                        break
            proc.terminate()
            
            return {
                'result': f'📋 {container} 日志 (最近 {tail} 行)',
                'logs': lines[-100:],  # 限制输出
                'total_lines': len(lines),
                'truncated': True
            }
        else:
            stdout, _ = proc.communicate(timeout=timeout)
            logs = stdout.split('\n')[-tail:]
            
            return {
                'result': f'📋 {container} 日志 (最后 {tail} 行)',
                'logs': logs,
                'total_lines': len(logs)
            }
            
    except Exception as e:
        return {'error': str(e), 'success': False}


# ==================== 网络工具 ====================

def nslookup_handler(args: Dict, context: Any) -> Dict:
    """
    DNS 查询
    
    用法: /nslookup --hostname <domain>
    
    Args:
        hostname: 要查询的主机名
    """
    hostname = args.get('hostname', '').strip()
    if not hostname:
        return {'error': '请指定主机名 (--hostname)'}
    
    # 尝试多种 DNS 查询方式
    results = {}
    
    # 方法1: 使用 socket.gethostbyname
    try:
        import socket
        ip = socket.gethostbyname(hostname)
        results['A_record'] = ip
    except Exception as e:
        results['socket_error'] = str(e)
    
    # 方法2: 使用 host 命令（如果可用）
    if shutil.which('host'):
        result = _run_cmd(['host', hostname], timeout=5)
        if result['success']:
            results['host_output'] = result['stdout']
    
    # 方法3: 使用 nslookup 命令（如果可用）
    if shutil.which('nslookup'):
        result = _run_cmd(['nslookup', hostname], timeout=5)
        if result['success']:
            results['nslookup_output'] = result['stdout']
    
    # 方法4: 使用 dig 命令（如果可用，最详细）
    if shutil.which('dig'):
        result = _run_cmd(['dig', '+short', hostname], timeout=5)
        if result['success']:
            ips = [ip for ip in result['stdout'].split('\n') if ip.strip()]
            results['dig_ips'] = ips
    
    if results:
        return {
            'result': f'🌐 DNS 查询结果: {hostname}',
            'hostname': hostname,
            'details': results
        }
    else:
        return {'error': f'DNS 查询失败: {hostname}'}


def netstat_handler(args: Dict, context: Any) -> Dict:
    """
    网络连接查看
    
    用法: /netstat [--listen] [--tcp] [--udp]
    
    Args:
        listen: 只显示监听端口
        tcp: 只显示 TCP 连接
        udp: 只显示 UDP 连接
    """
    listen_only = args.get('listen', False)
    tcp_only = args.get('tcp', False)
    udp_only = args.get('udp', False)
    
    # 使用 ss 替代 netstat（更现代）
    if shutil.which('ss'):
        cmd = ['ss', '-tuln'] if listen_only else ['-tunap']
        
        if tcp_only and not udp_only:
            cmd = ['-tln'] if listen_only else ['-tan']
        elif udp_only and not tcp_only:
            cmd = ['-uln'] if listen_only else ['-uan']
        
        result = _run_cmd(cmd, timeout=5)
        
        if result['success']:
            lines = result['stdout'].split('\n')
            connections = []
            for line in lines[1:]:
                if line.strip():
                    connections.append(line.strip())
            
            return {
                'result': f'🔗 网络连接 ({len(connections)} 条)',
                'connections': connections[:30],
                'total': len(connections)
            }
    
    # 回退到 netstat
    elif shutil.which('netstat'):
        cmd = ['netstat', '-tuln'] if listen_only else ['-tunap']
        result = _run_cmd(cmd, timeout=5)
        
        if result['success']:
            return {
                'result': f'🔗 网络连接',
                'output': result['stdout'][:3000]
            }
    
    return {'error': 'ss/netstat 命令不可用'}


# ==================== 文本处理工具 ====================

def xargs_handler(args: Dict, context: Any) -> Dict:
    """
    Xargs - 将输入转换为命令参数
    
    用法: /xargs --items <item1,item2,...> --command <template>
    
    Args:
        items: 输入项列表（逗号分隔）
        command: 命令模板（使用 {} 作为占位符）
        max_args: 最大并行数
    """
    items_str = args.get('items', '')
    command_template = args.get('command', '')
    max_args = args.get('max_args', 10)
    
    if not items_str or not command_template:
        return {'error': '请指定 --items 和 --command'}
    
    items = [item.strip() for item in items_str.split(',') if item.strip()]
    
    if not items:
        return {'error': '没有有效的输入项'}
    
    results = []
    errors = []
    
    for i, item in enumerate(items[:max_args]):
        try:
            cmd = command_template.replace('{}', item)
            
            # 安全检查：只允许基本命令
            dangerous = ['rm -rf', '>', '|', '&&', ';', '$(', '`']
            if any(d in cmd for d in dangerous):
                errors.append(f'{item}: 命令包含危险操作')
                continue
            
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=10
            )
            
            results.append({
                'input': item,
                'output': result.stdout.strip()[:500],
                'return_code': result.returncode,
                'success': result.returncode == 0
            })
            
        except subprocess.TimeoutExpired:
            errors.append(f'{item}: 超时')
        except Exception as e:
            errors.append(f'{item}: {str(e)}')
    
    return {
        'result': f'✅ 处理完成: {len(results)} 成功, {len(errors)} 失败',
        'processed': len(results) + len(errors),
        'successful': len(results),
        'failed': len(errors),
        'results': results[:20],
        'errors': errors[:10]
    }


# ==================== 压缩解压工具 ====================

def tar_handler(args: Dict, context: Any) -> Dict:
    """
    TAR 归档操作
    
    用法: /tar --action <create|extract|list> --path <archive_path> [options]
    
    Args:
        action: 操作类型 (create/extract/list)
        path: 归档文件路径
        files: 要压缩的文件/目录（create 时需要）
        output_dir: 解压目录（extract 时需要）
        compress: 压缩格式 (gz|bz2|xz|none)
    """
    action = args.get('action', '').lower()
    path = Path(args.get('path', ''))
    
    if not action or not path:
        return {'error': '请指定 --action 和 --path'}
    
    try:
        if action == 'list':
            if not path.exists():
                return {'error': f'归档不存在: {path}'}
            
            mode = 'r'
            compress = args.get('compress', '')
            if compress == 'gz':
                mode = 'r:gz'
            elif compress == 'bz2':
                mode = 'r:bz2'
            elif compress == 'xz':
                mode = 'r:xz'
            
            with tarfile.open(path, mode) as tar:
                members = tar.getmembers()
                file_list = []
                total_size = 0
                
                for m in members[:100]:  # 限制数量
                    file_list.append({
                        'name': m.name,
                        'size': m.size,
                        'is_dir': m.isdir(),
                        'mtime': m.mtime
                    })
                    total_size += m.size
                
                return {
                    'result': f'📦 归档内容: {path.name} ({len(members)} 项)',
                    'files': file_list,
                    'total_files': len(members),
                    'total_size': total_size,
                    'compressed_size': path.stat().st_size
                }
        
        elif action == 'extract':
            output_dir = Path(args.get('output_dir', '.'))
            output_dir.mkdir(parents=True, exist_ok=True)
            
            mode = 'r:*'  # 自动检测
            with tarfile.open(path, mode) as tar:
                
                extract_members = []
                security_check_passed = True
                
                for member in tar.getmembers():
                    # 安全检查：防止路径遍历
                    full_path = output_dir / member.name
                    try:
                        full_path.resolve().relative_to(output_dir.resolve())
                    except ValueError:
                        security_check_passed = False
                        break
                    
                    extract_members.append(member)
                
                if not security_check_passed:
                    return {'error': '❌ 安全拒绝: 归档包含路径遍历攻击'}
                
                tar.extractall(output_dir, members=extract_members)
                
                return {
                    'result': f'✅ 解压完成: → {output_dir}',
                    'extracted_count': len(extract_members),
                    'destination': str(output_dir)
                }
        
        elif action == 'create':
            files = args.get('files', [])
            if isinstance(files, str):
                files = [f.strip() for f in files.split(',') if f.strip()]
            
            if not files:
                return {'error': '请指定要压缩的文件 (--files)'}
            
            compress = args.get('compress', 'gz')
            mode_map = {'gz': 'w:gz', 'bz2': 'w:bz2', 'xz': 'w:xz', 'none': 'w:'}
            mode = mode_map.get(compress, 'w:gz')
            
            with tarfile.open(str(path), mode) as tar:
                added = 0
                for f in files:
                    p = Path(f)
                    if p.exists():
                        tar.add(p, arcname=p.name)
                        added += 1
            
            if added > 0:
                size = path.stat().st_size
                return {
                    'result': f'✅ 归档创建成功: {path} ({added} 项, {size:,} bytes)'
                }
            else:
                return {'error': '没有找到任何有效文件'}
        
        else:
            return {'error': f'不支持的操作: {action} (支持: list, extract, create)'}
            
    except tarfile.TarError as e:
        return {'error': f'TAR 错误: {str(e)}'}
    except PermissionError:
        return {'error': '权限不足'}
    except Exception as e:
        return {'error': f'操作失败: {str(e)}'}


# ==================== 进程管理工具 ====================

def kill_handler(args: Dict, context: Any) -> Dict:
    """
    终止进程
    
    用法: /kill --pid <pid>|--name <name> [--signal <signal>] [--force]
    
    Args:
        pid: 进程 ID
        name: 进程名称（模糊匹配）
        signal: 信号 (TERM|KILL|HUP|INT)
        force: 强制终止 (-9)
    """
    pid = args.get('pid')
    name = args.get('name', '').strip()
    signal_name = args.get('signal', 'TERM').upper()
    force = args.get('force', False)
    
    if not pid and not name:
        return {'error': '请指定 --pid 或 --name'}
    
    signals = {
        'TERM': 15,
        'KILL': 9,
        'HUP': 1,
        'INT': 2,
        'STOP': 19,
        'CONT': 18
    }
    
    sig = signals.get(signal_name, 15)
    if force:
        sig = 9  # SIGKILL
    
    killed = []
    errors = []
    
    if pid:
        try:
            pid_int = int(pid)
            os.kill(pid_int, sig)
            killed.append({'pid': pid_int, 'signal': signal_name})
        except ProcessLookupError:
            errors.append(f'进程不存在: PID {pid}')
        except PermissionError:
            errors.append(f'无权终止进程: PID {pid}')
        except Exception as e:
            errors.append(f'终止失败 PID {pid}: {e}')
    
    if name:
        import psutil
        
        found = False
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                info = proc.info
                if name.lower() in info['name'].lower():
                    os.kill(info['pid'], sig)
                    killed.append({
                        'pid': info['pid'],
                        'name': info['name'],
                        'signal': signal_name
                    })
                    found = True
            except (psutil.NoSuchProcess, ProcessLookupError):
                pass
            except PermissionError:
                errors.append(f'无权终止: {info["name"]} (PID {info["pid"]})')
            except Exception as e:
                errors.append(f'终止失败: {e}')
        
        if not found:
            errors.append(f'未找到进程: {name}')
    
    return {
        'result': f'✅ 已终止 {len(killed)} 个进程' if killed else '❌ 未能终止任何进程',
        'killed': killed,
        'errors': errors,
        'signal_used': sig,
        'signal_name': signal_name
    }


# 尝试导入 psutil，如果不可用则简化 kill 功能
try:
    import psutil
except ImportError:
    def kill_handler(args: Dict, context: Any) -> Dict:
        """简化版 kill（仅支持 PID）"""
        pid = args.get('pid')
        force = args.get('force', False)
        
        if not pid:
            return {'error': '请指定 --pid (psutil 未安装，不支持按名称查找)'}
        
        sig = 9 if force else 15
        
        try:
            os.kill(int(pid), sig)
            return {'result': f'✅ 进程 {pid} 已终止', 'signal': sig}
        except ProcessLookupError:
            return {'error': f'进程不存在: PID {pid}'}
        except PermissionError:
            return {'error': f'无权终止进程: PID {pid}'}
        except Exception as e:
            return {'error': str(e)}


# ==================== 命令字典 ====================

WEEK6_ADDITIONAL_TOOLS = {
    'docker_ps': {
        'name': 'docker_ps',
        'description': '列出 Docker 容器',
        'handler': docker_ps_handler,
        'examples': ['/docker_ps --all', '/docker_ps --format json']
    },
    'docker_logs': {
        'name': 'docker_logs',
        'description': '查看容器日志',
        'handler': docker_logs_handler,
        'examples': ['/docker_logs --container myapp --tail 100']
    },
    'nslookup': {
        'name': 'nslookup',
        'description': 'DNS 查询',
        'handler': nslookup_handler,
        'examples': ['/nslookup --hostname google.com']
    },
    'netstat': {
        'name': 'netstat',
        'description': '网络连接查看',
        'handler': netstat_handler,
        'examples': ['/netstat --listen', '/netstat --tcp']
    },
    'xargs': {
        'name': 'xargs',
        'description': '批量执行命令',
        'handler': xargs_handler,
        'examples': ['/xargs --items "a,b,c" --command "echo {}"']
    },
    'tar': {
        'name': 'tar',
        'description': 'TAR 归档操作',
        'handler': tar_handler,
        'examples': [
            '/tar --action list --path archive.tar.gz',
            '/tar --action create --path backup.tar.gz --files dir1,dir2',
            '/tar --action extract --path archive.tar.gz --output_dir ./dest'
        ]
    },
    'kill': {
        'name': 'kill',
        'description': '终止进程',
        'handler': kill_handler,
        'examples': ['/kill --pid 12345', '/kill --name python --force']
    }
}

# 导出所有工具
__all__ = [
    'WEEK6_ADDITIONAL_TOOLS',
    'docker_ps_handler',
    'docker_logs_handler',
    'nslookup_handler',
    'netstat_handler',
    'xargs_handler',
    'tar_handler',
    'kill_handler'
]
