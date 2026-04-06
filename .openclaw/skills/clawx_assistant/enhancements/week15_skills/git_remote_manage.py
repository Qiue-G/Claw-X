"""---
name: git_remote_manage
version: "1.0.0"
description: 远程仓库管理（add/remove/rename/list）
author: ClawX Team
tags: ['git', 'remote', '管理']
commands: ["git_remote_manage"]
---"""

"""
git_remote_manage - Git 远程仓库管理
"""

def git_remote_manage_command(args: dict = None, context=None):
    import subprocess
    import shlex
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    action = None
    name = None
    url = None
    
    i = 0
    while i < len(parts):
        if parts[i] in ['--list', '-l']:
            action = 'list'
            i += 1
        elif parts[i] in ['--add', '-a'] and i + 2 < len(parts):
            action = 'add'
            name = parts[i + 1]
            url = parts[i + 2]
            i += 3
        elif parts[i] in ['--remove', '-r'] and i + 1 < len(parts):
            action = 'remove'
            name = parts[i + 1]
            i += 2
        elif parts[i] in ['--rename', '-n'] and i + 2 < len(parts):
            action = 'rename'
            name = parts[i + 1]
            new_name = parts[i + 2]
            i += 3
        else:
            i += 1
    
    if not action:
        return {"error": "必须指定操作: --list, --add, --remove, --rename"}
    
    try:
        if action == 'list':
            result = subprocess.run(['git', 'remote', '-v'], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git remote 执行失败: {result.stderr}"}
            return {"success": True, "output": result.stdout}
        elif action == 'add':
            if not name or not url:
                return {"error": "add 操作需要 name 和 url"}
            result = subprocess.run(['git', 'remote', 'add', name, url], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git remote add 失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 已添加远程仓库: {name} -> {url}"}
        elif action == 'remove':
            if not name:
                return {"error": "remove 操作需要 name"}
            result = subprocess.run(['git', 'remote', 'remove', name], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git remote remove 失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 已删除远程仓库: {name}"}
        elif action == 'rename':
            if not name or not new_name:
                return {"error": "rename 操作需要 old_name 和 new_name"}
            result = subprocess.run(['git', 'remote', 'rename', name, new_name], capture_output=True, text=True, timeout=10)
            if result.returncode != 0:
                return {"error": f"git remote rename 失败: {result.stderr}"}
            return {"success": True, "output": f"✅ 已重命名远程: {name} -> {new_name}"}
    except Exception as e:
        return {"error": str(e)}
