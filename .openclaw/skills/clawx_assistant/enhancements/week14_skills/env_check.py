"""---
name: env_check
version: "1.0.0"
description: 环境变量/配置检查
author: ClawX Team
tags: ['system', 'environment', 'configuration']
commands: ["env_check"]
---"""

import os
import subprocess
from pathlib import Path
from typing import List, Dict, Tuple


def env_check_command(args: str = "", **kwargs):
    """
    环境检查

    功能:
    1. 检查关键环境变量
    2. PATH 验证
    3. 配置文件检查
    4. 依赖工具版本

    参数:
    - vars: 指定变量名（逗号分隔）
    - check_tools: 检查工具列表（默认 python,git,node）

    示例:
    /env_check
    /env_check vars=PATH,PYTHONHOME
    /env_check --check-tools=python,git,npm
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

        check_vars = params.get('vars', '')
        check_tools = params.get('check-tools', 'python,git,node')

        lines = []
        lines.append("🔧 环境检查")
        lines.append("=" * 50)

        # 1. 系统信息
        lines.append("\n💻 系统信息:")
        lines.append(f"  OS: {os.name} ({sys.platform})")
        lines.append(f"  User: {os.getenv('USER', 'unknown')}")
        lines.append(f"  Home: {os.path.expanduser('~')}")

        # 2. 检查指定环境变量
        if check_vars:
            var_list = [v.strip() for v in check_vars.split(',')]
            lines.append(f"\n📝 环境变量检查 ({','.join(var_list)}):")
            for var in var_list:
                val = os.getenv(var)
                if val:
                    lines.append(f"  ✅ {var}={val}")
                else:
                    lines.append(f"  ❌ {var}=<未设置>")
        else:
            # 默认检查关键变量
            default_vars = ['PATH', 'HOME', 'LANG', 'SHELL', 'PYTHONPATH', 'GOPATH']
            lines.append("\n📝 关键环境变量:")
            for var in default_vars:
                val = os.getenv(var)
                if val:
                    # PATH 可能很长，截断显示
                    display = val if len(val) < 60 else val[:60] + '...'
                    lines.append(f"  ✅ {var}={display}")
                else:
                    lines.append(f"  ⚠️  {var}=<未设置>")

        # 3. PATH 验证
        lines.append("\n🔍 PATH 分析:")
        path_env = os.getenv('PATH', '')
        path_dirs = [p for p in path_env.split(':') if p]
        lines.append(f"  目录数量：{len(path_dirs)}")
        # 检查常见目录是否存在
        common_dirs = ['/usr/bin', '/bin', '/usr/local/bin', '/opt/bin', '/home/.local/bin']
        missing = [d for d in common_dirs if d not in path_dirs]
        if missing:
            lines.append(f"  ⚠️  缺失常用目录：{', '.join(missing)}")
        else:
            lines.append("  ✅ PATH 包含常用目录")

        # 4. 依赖工具检查
        if check_tools:
            tool_list = [t.strip() for t in check_tools.split(',')]
            lines.append(f"\n🛠️  工具版本检查:")
            for tool in tool_list:
                try:
                    # 尝试获取版本
                    if tool in ['node', 'nodejs']:
                        cmd = ['node', '--version']
                    elif tool == 'npm':
                        cmd = ['npm', '--version']
                    elif tool == 'python' or tool == 'python3':
                        cmd = [tool, '--version']
                    elif tool == 'git':
                        cmd = ['git', '--version']
                    elif tool == 'go':
                        cmd = ['go', 'version']
                    elif tool == 'rustc':
                        cmd = ['rustc', '--version']
                    else:
                        cmd = [tool, '--version']

                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                    if result.returncode == 0:
                        version = result.stdout.strip().split('\n')[0]
                        lines.append(f"  ✅ {tool}: {version}")
                    else:
                        lines.append(f"  ❌ {tool}: 未安装或不可用")
                except FileNotFoundError:
                    lines.append(f"  ❌ {tool}: 未找到")
                except Exception as e:
                    lines.append(f"  ⚠️  {tool}: 检查失败 ({e})")

        # 5. 配置文件检查（常见位置）
        lines.append("\n📁 配置文件检查:")
        config_files = [
            ('~/.bashrc', 'Bash 配置文件'),
            ('~/.zshrc', 'Zsh 配置文件'),
            ('~/.gitconfig', 'Git 配置'),
            ('~/.config/clawx', 'ClawX 配置目录'),
            ('/etc/hosts', '系统 hosts 文件'),
        ]
        for filepath, desc in config_files:
            expanded = os.path.expanduser(filepath)
            if os.path.exists(expanded):
                lines.append(f"  ✅ {desc}: {expanded}")
            else:
                lines.append(f"  ⚠️  {desc}: 未找到")

        # 6. 建议
        lines.append("\n💡 建议:")
        lines.append("  - 确保 PATH 包含常用工具目录")
        lines.append("  - 检查缺失的环境变量（如 GOROOT, NODE_PATH）")
        lines.append("  - 更新工具版本到推荐版本")
        lines.append("  - 检查配置文件语法正确性")

        return '\n'.join(lines)

    except Exception as e:
        return f"❌ 执行失败：{str(e)}"
