"""---
name: git_merge
version: "1.0.0"
description: 安全合并分支（冲突检测 + 自动提交）
author: ClawX Team
tags: ['git', 'merge', 'branch']
commands: ["git_merge"]
---"""

import subprocess
import sys
from pathlib import Path
from typing import Tuple, Optional


def git_merge_command(args: str = "", **kwargs):
    """
    安全合并分支

    功能:
    1. 检查当前分支状态（是否干净）
    2. 预检合并冲突（dry-run）
    3. 执行合并（可选自动提交）
    4. 冲突时提供解决建议

    参数:
    - branch: 要合并的分支名（必需）
    - commit: 是否自动提交（默认 False）
    - strategy: 合并策略（merge/ff-only/rebase）

    示例:
    /git_merge branch=main commit=true
    /git_merge branch=feature/new --strategy=ff-only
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

        branch = params.get('branch')
        auto_commit = params.get('commit', 'false').lower() == 'true'
        strategy = params.get('strategy', 'merge')

        if not branch:
            return "❌ 错误：必须指定要合并的分支\n用法: /git_merge branch=<分支名> [commit=true|false] [strategy=merge|ff-only|rebase]"

        # 1. 检查是否在 git 仓库
        result = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'],
                              capture_output=True, text=True)
        if result.returncode != 0 or result.stdout.strip() != 'true':
            return "❌ 当前目录不是 git 仓库"

        # 2. 获取当前分支
        result = subprocess.run(['git', 'branch', '--show-current'],
                              capture_output=True, text=True)
        current_branch = result.stdout.strip()
        if not current_branch:
            return "❌ 无法确定当前分支（detached HEAD?）"

        # 3. 检查工作区是否干净
        result = subprocess.run(['git', 'status', '--porcelain'],
                              capture_output=True, text=True)
        if result.stdout.strip():
            return f"❌ 工作区有未提交的更改，请先提交或暂存\n{result.stdout}"

        # 4. 检查目标分支是否存在
        result = subprocess.run(['git', 'branch', '--list', branch],
                              capture_output=True, text=True)
        if not result.stdout.strip():
            return f"❌ 分支 '{branch}' 不存在"

        # 5. 获取远程对应分支（如果存在）
        remote_branch = f"origin/{branch}" if branch != 'main' and branch != 'master' else None
        if remote_branch:
            result = subprocess.run(['git', 'ls-remote', '--heads', 'origin', branch],
                                  capture_output=True, text=True)
            if result.stdout.strip():
                # 远程分支存在，提示拉取
                return f"⚠️  远程分支 {branch} 存在，建议先拉取更新后再合并\n请运行: git fetch origin {branch}"

        # 6. 执行预检（dry-run）
        merge_cmd = ['git', 'merge', '--no-commit', '--no-ff', branch] if strategy == 'merge' else ['git', 'merge', '--ff-only', branch]
        result = subprocess.run(merge_cmd + ['--no-commit'],
                              capture_output=True, text=True)
        if result.returncode != 0:
            # 可能冲突
            if 'CONFLICT' in result.stderr or 'conflict' in result.stderr.lower():
                # 回滚预检
                subprocess.run(['git', 'merge', '--abort'], capture_output=True)
                return f"❌ 合并将产生冲突！\n{result.stderr}\n💡 建议：\n  1. 使用 `git status` 查看冲突文件\n  2. 手动解决冲突\n  3. `git add <文件>` 标记已解决\n  4. `git commit` 完成合并"
            else:
                subprocess.run(['git', 'merge', '--abort'], capture_output=True)
                return f"❌ 预检失败：{result.stderr}"

        # 预检成功，回滚
        subprocess.run(['git', 'merge', '--abort'], capture_output=True)

        # 7. 执行实际合并
        merge_cmd = ['git', 'merge']
        if strategy == 'ff-only':
            merge_cmd.append('--ff-only')
        elif strategy == 'rebase':
            merge_cmd = ['git', 'rebase', branch]
        else:
            merge_cmd.extend(['--no-ff'] if auto_commit else ['--no-commit', '--no-ff'])

        merge_cmd.append(branch)
        result = subprocess.run(merge_cmd, capture_output=True, text=True)

        if result.returncode != 0:
            subprocess.run(['git', 'merge', '--abort'], capture_output=True)
            return f"❌ 合并失败：{result.stderr}"

        # 8. 如果需要自动提交
        if auto_commit and strategy != 'rebase':
            commit_msg = f"Merge branch '{branch}' into {current_branch}"
            subprocess.run(['git', 'commit', '-m', commit_msg], capture_output=True, text=True)

        # 9. 输出结果
        if strategy == 'rebase':
            output = f"✅ 成功 rebase 分支 '{branch}' 到 {current_branch}"
        else:
            output = f"✅ 成功合并分支 '{branch}' 到 {current_branch}"
            if auto_commit:
                output += "（已自动提交）"
            else:
                output += "\n💡 请检查并手动提交（git commit）"

        return output

    except Exception as e:
        return f"❌ 执行失败：{str(e)}\n请确保已安装 git 并在仓库目录内。"
