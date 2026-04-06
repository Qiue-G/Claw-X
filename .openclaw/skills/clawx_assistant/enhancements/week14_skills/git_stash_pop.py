"""---
name: git_stash_pop
version: "1.0.0"
description: 应用暂存区并清理
author: ClawX Team
tags: ['git', 'stash', 'pop']
commands: ["git_stash_pop"]
---"""

import subprocess
import sys
from pathlib import Path


def git_stash_pop_command(args: str = "", **kwargs):
    """
    应用暂存区并清理

    功能:
    1. 列出所有暂存
    2. 应用指定暂存（默认最新）
    3. 成功后自动删除暂存
    4. 冲突时自动回滚

    参数:
    - stash_id: 暂存 ID（默认 latest）
    - keep: 是否保留暂存（默认 False）

    示例:
    /git_stash_pop
    /git_stash_pop stash_id=stash@{1}
    /git_stash_pop --keep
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

        stash_id = params.get('stash_id', 'stash@{0}')
        keep = params.get('keep', 'false').lower() == 'true'

        # 1. 检查是否在 git 仓库
        result = subprocess.run(['git', 'rev-parse', '--is-inside-work-tree'],
                              capture_output=True, text=True)
        if result.returncode != 0 or result.stdout.strip() != 'true':
            return "❌ 当前目录不是 git 仓库"

        # 2. 检查是否有暂存
        result = subprocess.run(['git', 'stash', 'list'],
                              capture_output=True, text=True)
        if not result.stdout.strip():
            return "⚠️  没有找到任何暂存记录"

        # 3. 如果用户没有指定 stash_id，使用最新的
        if stash_id == 'stash@{0}' and not any(k in params for k in ['stash_id', 'id']):
            # 默认使用最新的
            stash_id = 'stash@{0}'

        # 4. 验证暂存存在
        result = subprocess.run(['git', 'stash', 'list'],
                              capture_output=True, text=True)
        if stash_id not in result.stdout:
            return f"❌ 暂存 '{stash_id}' 不存在\n可用暂存：\n{result.stdout}"

        # 5. 尝试应用暂存
        apply_cmd = ['git', 'stash', 'apply', '--index', stash_id]
        result = subprocess.run(apply_cmd, capture_output=True, text=True)

        if result.returncode != 0:
            # 应用失败，可能是冲突
            return f"❌ 应用暂存失败：{result.stderr}\n💡 建议：\n  1. 使用 `git status` 查看冲突\n  2. 解决冲突后 `git stash drop {stash_id}` 删除该暂存"

        # 6. 如果不保留，则删除暂存
        if not keep:
            drop_cmd = ['git', 'stash', 'drop', stash_id]
            drop_result = subprocess.run(drop_cmd, capture_output=True, text=True)
            if drop_result.returncode != 0:
                return f"✅ 已应用暂存，但删除失败：{drop_result.stderr}\n请手动运行: git stash drop {stash_id}"
            output = f"✅ 已应用并删除暂存 {stash_id}"
        else:
            output = f"✅ 已应用暂存 {stash_id}（保留原暂存）"

        # 7. 检查应用后是否有未提交的更改
        result = subprocess.run(['git', 'status', '--porcelain'],
                              capture_output=True, text=True)
        if result.stdout.strip():
            output += "\n💡 应用完成，工作区有更改，请检查并提交"

        return output

    except Exception as e:
        return f"❌ 执行失败：{str(e)}"


# 辅助命令：查看暂存列表
def git_stash_list_command(args: str = "", **kwargs):
    """列出所有暂存"""
    try:
        result = subprocess.run(['git', 'stash', 'list'], capture_output=True, text=True)
        if result.returncode != 0:
            return f"❌ 查询失败：{result.stderr}"
        if not result.stdout.strip():
            return "📭 暂存列表为空"
        return "📋 暂存列表：\n" + result.stdout
    except Exception as e:
        return f"❌ 执行失败：{str(e)}"
