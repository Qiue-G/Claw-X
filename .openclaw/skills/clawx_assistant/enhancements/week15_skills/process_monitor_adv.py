"""---
name: process_monitor_adv
version: "1.0.0"
description: 高级进程监控（树形显示、资源排序、查找）
author: ClawX Team
tags: ['system', 'process', 'monitor']
commands: ["process_monitor_adv"]
---"""

"""
process_monitor_adv - 高级进程监控
"""

def process_monitor_adv_command(args: dict = None, context=None):
    import subprocess
    import shlex
    import platform
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    limit = 20
    sort_field = 'cpu'
    find_pattern = None
    tree_view = False
    
    i = 0
    while i < len(parts):
        if parts[i] == '--limit' and i + 1 < len(parts):
            try:
                limit = int(parts[i + 1])
            except:
                limit = 20
            i += 2
        elif parts[i] == '--sort' and i + 1 < len(parts):
            sort_field = parts[i + 1].lower()
            i += 2
        elif parts[i] == '--find' and i + 1 < len(parts):
            find_pattern = parts[i + 1]
            i += 2
        elif parts[i] == '--tree':
            tree_view = True
            i += 1
        else:
            i += 1
    
    try:
        system = platform.system()
        if system == 'Windows':
            cmd = ['tasklist']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"命令执行失败: {result.stderr}"}
            lines = result.stdout.strip().split('\n')
            output_lines = lines[:limit+2]
            output = '\n'.join(output_lines)
        else:
            if tree_view:
                try:
                    cmd = ['pstree', '-p', '-a']
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        output = result.stdout[:4000]
                    else:
                        raise Exception("pstree 不可用")
                except:
                    cmd = ['ps', 'aux']
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode != 0:
                        return {"error": f"命令执行失败: {result.stderr}"}
                    lines = result.stdout.strip().split('\n')
                    header = lines[0]
                    processes = lines[1:]
                    
                    def get_sort_key(line):
                        parts = line.split()
                        if sort_field == 'cpu':
                            try:
                                return float(parts[2])
                            except:
                                return 0.0
                        elif sort_field == 'mem':
                            try:
                                return float(parts[3])
                            except:
                                return 0.0
                        else:
                            return 0.0
                    processes.sort(key=get_sort_key, reverse=True)
                    output_lines = [header] + processes[:limit]
                    output = '\n'.join(output_lines)
            else:
                cmd = ['ps', 'aux']
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                if result.returncode != 0:
                    return {"error": f"命令执行失败: {result.stderr}"}
                lines = result.stdout.strip().split('\n')
                header = lines[0]
                processes = lines[1:]
                
                if find_pattern:
                    processes = [p for p in processes if find_pattern.lower() in p.lower()]
                
                def get_sort_key(line):
                    parts = line.split()
                    if sort_field == 'cpu':
                        try:
                            return float(parts[2])
                        except:
                            return 0.0
                    elif sort_field == 'mem':
                        try:
                            return float(parts[3])
                        except:
                            return 0.0
                    else:
                        return 0.0
                processes.sort(key=get_sort_key, reverse=True)
                output_lines = [header] + processes[:limit]
                output = '\n'.join(output_lines)
        
        return {"success": True, "output": output}
    
    except Exception as e:
        return {"error": str(e)}
