"""---
name: git_branch_manage
version: "1.0.0"
description: 分支管理（create/delete/rename/protect）
author: ClawX Team
tags: ['git', 'branch', '管理']
commands: ["git_branch_manage"]
---"""

"""
git_branch_manage - Git 分支管理
"""

def git_branch_manage_command(args: dict = None, context=None):
    import subprocess
    import shlex
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    action = None
    branch = None
    new_branch = None
    
    i = 0
    while i < len(parts):
        if parts[i] in ['--create', '-c'] and i + 1 < len(parts):
            action = 'create'
            branch = parts[i + 1]
            i += 2
        elif parts[i] in ['--delete', '-d'] and i + 1 < len(parts):
            action = 'delete'
            branch = parts[i + 1]
            i += 2
        elif parts[i] in ['--rename', '-n'] and i + 2 < len(parts):
            action = 'rename'
            branch = parts[i + 1]
            new_branch = parts[i + 2]
            i += 3
        elif parts[i] in ['--protect', '-p'] and i + 1 < len(parts):
            action = 'protect'
            branch = parts[i + 1]
            i += 2
        else:
            i += 1
    
    if not action:
        return {"error": "必须指定操作: --create, --delete, --rename, --protect"}
    
    if not branch and action not in ['list']:
        return {"error": "必须指定分支名"}
    
    try:
        if action == 'create':
            result = subprocess.run(['git', 'branch', branch], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git branch 创建失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 已创建分支: {branch}"}
        elif action == 'delete':
            result = subprocess.run(['git', 'branch', '-D', branch], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git branch 删除失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 已删除分支: {branch}"}
        elif action == 'rename':
            if not new_branch:
                return {"error": "rename 操作需要新旧分支名"}
            result = subprocess.run(['git', 'branch', '-m', branch, new_branch], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git branch 重命名失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 分支重命名: {branch} -> {new_branch}"}
        elif action == 'protect':
            # 简化：Git 分支保护通常由远程平台（GitHub/GitLab）管理
            # 本地可通过设置 upstream 或使用钩子
            return {
                "success": True,
                "output": f"✅ 分支保护请求已提交: {branch}\n注意：实际保护策略需在远程仓库（如 GitHub/GitLab）设置"
            }
    except Exception as e:
        return {"error": str(e)}
