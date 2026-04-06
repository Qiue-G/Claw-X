"""---
name: network_diag
version: "1.0.0"
description: 网络诊断（ping + DNS + 路由）
author: ClawX Team
tags: ['network', 'diagnosis', 'connectivity']
commands: ["network_diag"]
---"""

import subprocess
import sys
import socket
from pathlib import Path
from typing import Tuple, Optional


def network_diag_command(args: str = "", **kwargs):
    """
    网络诊断

    功能:
    1. Ping 测试（延迟 + 丢包）
    2. DNS 解析检查
    3. 路由追踪
    4. 端口连通性

    参数:
    - host: 目标主机（默认 8.8.8.8）
    - count: ping 次数（默认 4）
    - dns: DNS 服务器（默认系统配置）

    示例:
    /network_diag
    /network_diag host=google.com
    /network_diag --count=10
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

        host = params.get('host', '8.8.8.8')
        count = int(params.get('count', 4))
        dns_server = params.get('dns', None)

        lines = []
        lines.append("🌐 网络诊断")
        lines.append("=" * 50)
        lines.append(f"目标主机：{host}")

        # 1. Ping 测试
        lines.append("\n📍 Ping 测试:")
        ping_cmd = ['ping', '-c', str(count), host]
        result = subprocess.run(ping_cmd, capture_output=True, text=True, timeout=15)
        if result.returncode == 0:
            lines.append(result.stdout)
        else:
            lines.append(f"❌ Ping 失败：{result.stderr}")

        # 2. DNS 解析检查
        lines.append("\n🔍 DNS 解析:")
        try:
            ips = socket.getaddrinfo(host, None, socket.AF_INET)
            ip_list = list(set([ip[4][0] for ip in ips]))
            lines.append(f"  {host} → {', '.join(ip_list)}")
        except socket.gaierror as e:
            lines.append(f"❌ DNS 解析失败：{e}")

        # 3. 路由追踪（traceroute，如果可用）
        lines.append("\n🗺️  路由追踪 (traceroute):")
        try:
            traceroute_cmd = ['traceroute', '-n', '-m', '30', host]
            result = subprocess.run(traceroute_cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                lines.append(result.stdout)
            else:
                lines.append(f"  不可用或失败：{result.stderr}")
        except FileNotFoundError:
            lines.append("  未安装 traceroute，跳过")
        except Exception as e:
            lines.append(f"  错误：{e}")

        # 4. 端口连通性检查（80/443 常用）
        lines.append("\n🔌 端口连通性:")
        for port in [80, 443]:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(3)
                result = sock.connect_ex((host, port))
                if result == 0:
                    lines.append(f"  ✅ {host}:{port} 开放")
                else:
                    lines.append(f"  ❌ {host}:{port} 关闭 (错误码 {result})")
                sock.close()
            except Exception as e:
                lines.append(f"  ❌ {host}:{port} 检查失败：{e}")

        # 5. DNS 服务器检查（如果指定）
        if dns_server:
            lines.append(f"\n🏷️  DNS 服务器检查 ({dns_server}):")
            try:
                # 使用 nslookup 或 dig
                for test_domain in ['google.com', 'example.com']:
                    cmd = ['nslookup', test_domain, dns_server]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
                    if result.returncode == 0 and 'Address' in result.stdout:
                        lines.append(f"  ✅ {test_domain} 解析成功")
                    else:
                        lines.append(f"  ❌ {test_domain} 解析失败：{result.stderr}")
            except Exception as e:
                lines.append(f"  检查失败：{e}")

        # 6. 建议
        lines.append("\n💡 解读建议:")
        lines.append("  - Ping 高延迟/丢包 → 网络拥堵或路由问题")
        lines.append("  - DNS 解析失败 → DNS 配置或网络连通性")
        lines.append("  - 端口关闭 → 服务未运行或防火墙")
        lines.append("  - traceroute 跳数异常 → 中间节点问题")

        return '\n'.join(lines)

    except subprocess.TimeoutExpired:
        return "❌ 网络诊断超时（可能是防火墙阻止）"
    except Exception as e:
        return f"❌ 执行失败：{str(e)}"
