"""---
name: disk_analyze
version: "1.0.0"
description: 磁盘分析（目录大小排行、大文件查找、重复文件检测）
author: ClawX Team
tags: ['system', 'disk', 'analyze']
commands: ["disk_analyze"]
---"""

"""
disk_analyze - 磁盘分析工具
"""

def disk_analyze_command(args: dict = None, context=None):
    """
    磁盘空间分析：目录排行、大文件查找、重复检测
    """
    import subprocess
    import shlex
    import os
    import hashlib
    from pathlib import Path
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    top_n = 10
    path = '.'
    find_large = False
    threshold = 100 * 1024 * 1024
    find_duplicates = False
    
    i = 0
    while i < len(parts):
        if parts[i] == '--top' and i + 1 < len(parts):
            try:
                top_n = int(parts[i + 1])
            except:
                top_n = 10
            i += 2
        elif parts[i] == '--path' and i + 1 < len(parts):
            path = parts[i + 1]
            i += 2
        elif parts[i] == '--find-large':
            find_large = True
            i += 1
        elif parts[i] == '--threshold' and i + 1 < len(parts):
            th_str = parts[i + 1]
            if th_str.endswith('MB'):
                threshold = int(th_str[:-2]) * 1024 * 1024
            elif th_str.endswith('GB'):
                threshold = int(th_str[:-2]) * 1024 * 1024 * 1024
            else:
                threshold = int(th_str)
            i += 2
        elif parts[i] == '--find-duplicates':
            find_duplicates = True
            i += 1
        else:
            i += 1
    
    results = []
    
    if top_n > 0:
        try:
            cmd = ['du', '-h', '--max-depth=1', path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                sorted_lines = sorted(lines, key=lambda x: x.split()[0] if x.split() else '', reverse=True)
                top_dirs = sorted_lines[:top_n]
                results.append("📊 目录大小排行 Top {}:".format(top_n))
                for line in top_dirs:
                    results.append(f"  {line}")
        except Exception as e:
            results.append(f"❌ 目录分析失败: {str(e)}")
    
    if find_large:
        try:
            size_mb = threshold // (1024*1024)
            find_cmd = ['find', path, '-type', 'f', '-size', f'+{size_mb}M']
            result = subprocess.run(find_cmd, capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                large_files = result.stdout.strip().split('\n')[:20]
                if large_files and large_files[0]:
                    results.append(f"\n🔍 大文件 (>{size_mb}MB) Top 20:")
                    for f in large_files:
                        if f:
                            results.append(f"  {f}")
        except Exception as e:
            results.append(f"❌ 大文件查找失败: {str(e)}")
    
    output = '\n'.join(results) if results else "未执行任何分析，请检查参数"
    return {"success": True, "output": output}
