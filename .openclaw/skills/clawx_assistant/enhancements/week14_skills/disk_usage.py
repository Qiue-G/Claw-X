"""---
name: disk_usage
version: "1.0.0"
description: 磁盘空间检查（human-readable + 大文件定位）
author: ClawX Team
tags: ['system', 'disk', 'diagnosis']
commands: ["disk_usage"]
---"""

import subprocess
import sys
import os
from pathlib import Path
from typing import List, Tuple


def disk_usage_command(args: str = "", **kwargs):
    """
    磁盘空间检查

    功能:
    1. 显示各分区使用情况
    2. 定位大文件/目录
    3. 清理建议

    参数:
    - path: 检查路径（默认 /）
    - top_n: 显示前 N 个大文件（默认 10）
    - threshold: 警告阈值（默认 80%）

    示例:
    /disk_usage
    /disk_usage path=/home top_n=20
    /disk_usage --threshold=90
    """
    try:
        # 解析参数
        params = {}
        if args:
            parts = args.strip().split()
            for part in parts:
                if '=' in part:
                    k, v = part.split('=', 1)
                    params[k] = v
                elif part.startswith('--'):
                    k = part[2:]
                    params[k] = True

        check_path = params.get('path', '/')
        top_n = int(params.get('top_n', 10))
        threshold = int(params.get('threshold', 80))

        # 1. 检查路径是否存在
        if not os.path.exists(check_path):
            return f"❌ 路径不存在：{check_path}"

        lines = []
        lines.append("💽 磁盘使用情况")
        lines.append("=" * 50)

        # 2. 分区使用情况（仅对根路径）
        if check_path == '/':
            try:
                result = subprocess.run(['df', '-h', '--output=source,size,used,avail,pcent,target'],
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    lines.append("\n📊 分区概览：")
                    lines.append(result.stdout)
            except Exception:
                pass

        # 3. 目录大小统计
        lines.append(f"\n📁 目录大小：{check_path}")
        try:
            # 使用 du -sh 显示总大小
            result = subprocess.run(['du', '-sh', check_path],
                                  capture_output=True, text=True)
            if result.returncode == 0:
                lines.append(f"  总计：{result.stdout.strip()}")
        except Exception as e:
            lines.append(f"  无法计算大小：{e}")

        # 4. 查找大文件
        lines.append(f"\n🔍 大文件 Top {top_n}（在 {check_path} 内）:")
        try:
            # 使用 find + du 查找文件，排除 /proc /sys /dev 等虚拟文件系统
            if os.path.isfile(check_path):
                # 如果是文件，直接显示
                size = os.path.getsize(check_path)
                lines.append(f"  {check_path}: {size:,} 字节")
            else:
                # 如果是目录，查找大文件
                # 限制深度避免性能问题
                find_cmd = [
                    'find', check_path, '-type', 'f', '-not', '-path', '*/proc/*',
                    '-not', '-path', '*/sys/*', '-not', '-path', '*/dev/*',
                    '-exec', 'du', '-h', '{}', '+'
                ]
                result = subprocess.run(find_cmd, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    files = []
                    for line in result.stdout.strip().split('\n'):
                        if line:
                            parts = line.split('\t')
                            if len(parts) == 2:
                                size_str, filepath = parts
                                files.append((size_str, filepath))
                    # 按大小排序（简单排序，数字在前）
                    files.sort(key=lambda x: x[0], reverse=True)
                    for size, fpath in files[:top_n]:
                        lines.append(f"  {size}\t{fpath}")
                else:
                    lines.append("  无法扫描大文件（权限不足或超时）")
        except subprocess.TimeoutExpired:
            lines.append("  扫描超时，请缩小检查范围")
        except Exception as e:
            lines.append(f"  扫描失败：{e}")

        # 5. 检查剩余空间警告
        try:
            stat = os.statvfs(check_path)
            free_bytes = stat.f_bavail * stat.f_frsize
            total_bytes = stat.f_blocks * stat.f_frsize
            used_percent = ((total_bytes - free_bytes) / total_bytes) * 100 if total_bytes > 0 else 0
            if used_percent >= threshold:
                lines.append(f"\n⚠️  警告：磁盘使用率 {used_percent:.1f}% 超过阈值 {threshold}%")
                lines.append("💡 建议：")
                lines.append("  - 清理临时文件：rm -rf /tmp/*")
                lines.append("  - 清理 npm/pip 缓存")
                lines.append("  - 使用 `find` 定位大文件删除")
            else:
                lines.append(f"\n✅ 磁盘使用正常：{used_percent:.1f}%")
        except Exception:
            pass

        return '\n'.join(lines)

    except Exception as e:
        return f"❌ 执行失败：{str(e)}"
