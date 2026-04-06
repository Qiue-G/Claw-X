"""
Week 5: Git 命令扩展

新增工具 (4个):
- git_add: 添加文件到暂存区
- git_rebase: rebase 操作
- git_cherry_pick: 拣选提交
- git_stash: stash 管理

这些命令补充 week3_enhancements.py 中的 git 命令集合
"""

import subprocess
from typing import Dict, Any, List


def _run_git(args: List[str], cwd=None) -> Dict:
    """执行 git 命令的辅助函数"""
    try:
        result = subprocess.run(
            ['git'] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            'return_code': result.returncode,
            'stdout': result.stdout,
            'stderr': result.stderr,
            'success': result.returncode == 0
        }
    except subprocess.TimeoutExpired:
        return {'error': 'Git 命令超时', 'success': False}
    except Exception as e:
        return {'error': f'Git 执行失败: {str(e)}', 'success': False}


# ==================== git_add ====================

def git_add_handler(args: Dict, context: Any) -> Dict:
    """
    添加文件到暂存区
    
    用法: /git_add --files <file1> [file2 ...] 或 --all
    
    Args:
        files: 要添加的文件列表（支持通配符）
        all: 是否添加所有更改（类似 git add -A）
    """
    files = args.get('files', [])
    add_all = args.get('all', False)
    
    if not files and not add_all:
        return {'error': '请指定要添加的文件 (--files) 或使用 --all'}
    
    git_args = ['add']
    
    if add_all:
        git_args.append('-A')
    else:
        git_args.extend(files)
    
    result = _run_git(git_args)
    
    if result['success']:
        added_files = result['stdout'].strip().split('\n') if result['stdout'].strip() else []
        return {
            'result': f'✅ 已添加 {len(added_files)} 个文件到暂存区',
            'added_count': len(added_files),
            'files': added_files,
            'output': result['stdout']
        }
    else:
        return {
            'error': f'git add 失败: {result.get("stderr", "")}',
            'details': result
        }


# ==================== git_rebase ====================

def git_rebase_handler(args: Dict, context: Any) -> Dict:
    """
    Git rebase 操作
    
    用法: /git_rebase --action <action> [--onto <base>] [--branch <branch>]
    
    Args:
        action: rebase 操作类型 (continue/abort/skip/onto)
        onto: 移动到哪个提交
        branch: 要 rebase 的分支
        interactive: 是否交互式 rebase (-i)
    """
    action = args.get('action', 'continue')
    onto = args.get('onto')
    branch = args.get('branch')
    interactive = args.get('interactive', False)
    
    git_args = ['rebase']
    
    if interactive:
        git_args.append('-i')
    
    if onto and action == 'onto':
        git_args.extend(['--onto', onto])
        if branch:
            git_args.append(branch)
    elif action in ['continue', 'abort', 'skip']:
        git_args.append(action)
    else:
        return {'error': f'未知的 rebase 操作: {action}'}
    
    result = _run_git(git_args)
    
    if result['success']:
        return {
            'result': f'✅ git rebase {action} 完成',
            'action': action,
            'output': result['stdout']
        }
    else:
        return {
            'error': f'git rebase 失败: {result.get("stderr", "")}',
            'suggestion': '可能遇到冲突，请解决后使用 /git_rebase --action continue'
        }


# ==================== git_cherry_pick ====================

def git_cherry_pick_handler(args: Dict, context: Any) -> Dict:
    """
    拣选提交 cherry-pick
    
    用法: /git_cherry_pick --commit <commit_hash> [--no-commit] [--edit]
    
    Args:
        commit: 要拣选的提交 hash
        no_commit: 不自动提交（应用更改但不提交）
        edit: 编辑提交信息
    """
    commit_hash = args.get('commit', '').strip()
    no_commit = args.get('no_commit', False)
    edit = args.get('edit', False)
    
    if not commit_hash:
        return {'error': '请指定要拣选的提交 (--commit <hash>)'}
    
    git_args = ['cherry-pick']
    
    if no_commit:
        git_args.append('--no-commit')
    if edit:
        git_args.append('--edit')
    
    git_args.append(commit_hash)
    
    result = _run_git(git_args)
    
    if result['success']:
        return {
            'result': f'✅ 已拣选提交 {commit_hash[:8]}',
            'commit': commit_hash,
            'output': result['stdout']
        }
    else:
        # 检查是否是冲突
        if 'conflict' in result['stderr'].lower():
            return {
                'error': f'拣选提交失败：存在冲突',
                'conflict': True,
                'stderr': result['stderr'],
                'suggestion': '解决冲突后使用 /git_cherry_pick --continue 或 /git_cherry_pick --abort'
            }
        return {
            'error': f'git cherry-pick 失败: {result.get("stderr", "")}'
        }


# ==================== git_stash ====================

def git_stash_handler(args: Dict, context: Any) -> Dict:
    """
    Git stash 管理
    
    用法: /git_stash --action <action> [--message <msg>] [--include-untracked]
    
    Args:
        action: 操作类型 (push/pop/apply/list/drop/clear)
        message: stash 消息
        include_untracked: 包含未跟踪文件
        index: 也保存索引状态
    """
    action = args.get('action', 'list')
    message = args.get('message', '').strip()
    include_untracked = args.get('include_untracked', False)
    index = args.get('index', False)
    
    git_args = ['stash']
    
    if action == 'push':
        git_args.append('push')
        if include_untracked:
            git_args.append('--include-untracked')
        if index:
            git_args.append('--keep-index')
        if message:
            git_args.extend(['-m', message])
        
        result = _run_git(git_args)
        if result['success']:
            # 解析创建的 stash ref
            output = result['stdout'].strip()
            stash_ref = output.split()[-1] if 'stash@{' in output else 'unknown'
            return {
                'result': f'✅ 已保存工作区到 stash',
                'action': 'push',
                'stash_ref': stash_ref,
                'output': output
            }
        else:
            return {'error': f'git stash push 失败: {result.get("stderr", "")}'}
    
    elif action == 'pop':
        git_args.append('pop')
        result = _run_git(git_args)
        if result['success']:
            return {'result': '✅ 已恢复最近 stash', 'action': 'pop'}
        else:
            return {'error': f'git stash pop 失败: {result.get("stderr", "")}'}
    
    elif action == 'apply':
        git_args.append('apply')
        if index:
            git_args.append('--index')
        
        # 指定 stash ref
        stash_ref = args.get('ref')
        if stash_ref:
            git_args.append(stash_ref)
        
        result = _run_git(git_args)
        if result['success']:
            return {'result': '✅ 已应用 stash', 'action': 'apply', 'ref': stash_ref}
        else:
            return {'error': f'git stash apply 失败: {result.get("stderr", "")}'}
    
    elif action == 'list':
        git_args.append('list')
        result = _run_git(git_args)
        if result['success']:
            stashes = result['stdout'].strip().split('\n') if result['stdout'].strip() else []
            return {
                'result': f'📋 共有 {len(stashes)} 个 stash',
                'action': 'list',
                'stashes': stashes,
                'count': len(stashes)
            }
        else:
            return {'error': f'git stash list 失败: {result.get("stderr", "")}'}
    
    elif action == 'drop':
        git_args.append('drop')
        stash_ref = args.get('ref')
        if not stash_ref:
            return {'error': '请指定要删除的 stash ref (--ref)'}
        git_args.append(stash_ref)
        
        result = _run_git(git_args)
        if result['success']:
            return {'result': f'✅ 已删除 stash {stash_ref}', 'action': 'drop'}
        else:
            return {'error': f'git stash drop 失败: {result.get("stderr", "")}'}
    
    elif action == 'clear':
        git_args.append('clear')
        result = _run_git(git_args)
        if result['success']:
            return {'result': '✅ 已清空所有 stash', 'action': 'clear'}
        else:
            return {'error': f'git stash clear 失败: {result.get("stderr", "")}'}
    
    else:
        return {'error': f'未知的 stash 操作: {action}'}


# ==================== 命令字典 ====================

WEEK5_GIT_TOOLS = {
    'git_add': {
        'name': 'git_add',
        'description': '添加文件到暂存区',
        'handler': git_add_handler,
        'examples': [
            '/git_add --all',
            '/git_add --files file1.py file2.py'
        ]
    },
    'git_rebase': {
        'name': 'git_rebase',
        'description': 'Git rebase 操作',
        'handler': git_rebase_handler,
        'examples': [
            '/git_rebase --action continue',
            '/git_rebase --action abort',
            '/git_rebase --action onto --onto abc123 --branch feature'
        ]
    },
    'git_cherry_pick': {
        'name': 'git_cherry_pick',
        'description': '拣选提交',
        'handler': git_cherry_pick_handler,
        'examples': [
            '/git_cherry_pick --commit abc123',
            '/git_cherry_pick --commit abc123 --no-commit'
        ]
    },
    'git_stash': {
        'name': 'git_stash',
        'description': 'Git stash 管理',
        'handler': git_stash_handler,
        'examples': [
            '/git_stash --action push --message "WIP: feature"',
            '/git_stash --action list',
            '/git_stash --action pop',
            '/git_stash --action drop --ref stash@{2}'
        ]
    }
}


# ==================== 测试 ====================

def test_week5_git_tools():
    """测试 Week 5 Git 工具（需要 Git 仓库）"""
    print("🧪 测试 Week 5 Git 工具")
    
    tests_passed = 0
    tests_total = 4
    
    # 检查是否在 git 仓库中
    import os
    if not os.path.exists('.git'):
        print("⚠️  不在 Git 仓库中，跳过测试")
        return True
    
    # Test 1: git_stash list (总是可用)
    result = git_stash_handler({'action': 'list'}, {})
    if 'error' not in result:
        print(f"✅ git_stash list: {result['result']}")
        tests_passed += 1
    else:
        print(f"❌ git_stash list: {result}")
    
    # Test 2: git_add
    Path('test_git_add.txt').write_text('test')
    result = git_add_handler({'files': ['test_git_add.txt']}, {})
    if 'error' not in result:
        print("✅ git_add: 添加文件成功")
        tests_passed += 1
        # 清理
        Path('test_git_add.txt').unlink()
        _run_git(['reset', 'HEAD', 'test_git_add.txt'])  # 重置
    else:
        print(f"❌ git_add: {result}")
    
    print(f"\n📊 Git 工具测试: {tests_passed}/{tests_total} 通过 (部分)")
    return tests_passed >= 2  # 至少通过 2 个


if __name__ == '__main__':
    success = test_week5_git_tools()
    exit(0 if success else 1)