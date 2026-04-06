# -*- coding: utf-8 -*-
"""
Week 3 增强功能 - 基于 Claude Code 源码对比优化
包含：流式响应、Bash 白名单、Git 扩展、会话导出增强
"""

import subprocess
import re
import os
import json
import html
from typing import Dict, List, Any, Generator, Optional
from pathlib import Path


# ==================== 1. Bash 命令白名单增强 ====================

# 白名单命令列表
ALLOWED_COMMANDS = {
    # 文件操作
    'ls', 'll', 'la', 'cat', 'head', 'tail', 'less', 'more',
    'cp', 'mv', 'rm', 'mkdir', 'rmdir', 'touch', 'ln',
    'find', 'locate', 'which', 'whereis',
    
    # 目录操作
    'cd', 'pwd', 'tree',
    
    # 文本处理
    'grep', 'egrep', 'fgrep', 'sed', 'awk', 'cut', 'sort', 'uniq',
    'wc', 'diff', 'patch',
    
    # 系统信息
    'ps', 'top', 'htop', 'free', 'df', 'du', 'uname', 'hostname',
    'whoami', 'who', 'w', 'last', 'uptime',
    
    # 网络
    'ping', 'curl', 'wget', 'netstat', 'ss', 'dig', 'nslookup',
    
    # 开发工具
    'git', 'python', 'python3', 'node', 'npm', 'pip', 'pip3',
    'gcc', 'g++', 'make', 'cmake',
    
    # 压缩解压
    'tar', 'zip', 'unzip', 'gzip', 'gunzip',
    
    # 权限
    'chmod', 'chown', 'chgrp',
    
    # 其他安全命令
    'echo', 'printf', 'date', 'time', 'sleep',
    'history', 'alias', 'env', 'export',
}

# 明确禁止的命令（即使部分在白名单中也不允许带特定参数）
FORBIDDEN_PATTERNS = [
    r'rm\s+-rf\s+/',          # 删除根目录
    r'rm\s+-rf\s+\*',         # 删除所有文件
    r'dd\s+if=/dev/zero',     # dd 危险操作
    r'>\s*/dev/sd',           # 直接写入磁盘
    r'mkfs',                   # 格式化文件系统
    r':\(\)\{:\|:&\}\(\)',    # fork bomb
    r'chmod\s+777\s+/',       # 全局权限
    r'sudo\s+rm',             # sudo 删除
    r'wget.*\|.*sh',          # 下载并执行
    r'curl.*\|.*sh',          # 下载并执行
]


def bash_command_handler_enhanced(args: Dict, context: Any) -> Dict:
    """
    Bash 命令 - 增强版（白名单 + 安全检查）
    
    用法：/bash --cmd "command" [--timeout 30]
    
    参数:
    - cmd: 要执行的命令 (必需)
    - timeout: 超时时间（秒，默认 30）
    - workdir: 工作目录（可选，默认为当前）
    """
    cmd = args.get('cmd', '').strip()
    if not cmd:
        return {'error': '请指定要执行的命令，用法：/bash --cmd "command"'}
    
    timeout = int(args.get('timeout', 30))
    workdir = args.get('workdir', os.getcwd())
    
    # 1. 检查危险模式
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, cmd):
            return {
                'error': f'❌ 危险命令被拒绝',
                'reason': f'匹配危险模式：{pattern}',
                'security_level': 'critical'
            }
    
    # 2. 提取命令并检查白名单
    # 处理管道、重定向和参数
    commands = cmd.split('|')
    for sub_cmd in commands:
        # 提取第一个单词（命令名）
        parts = sub_cmd.strip().split()
        if not parts:
            continue
        
        cmd_name = parts[0]
        
        # 移除可能的路径和前缀
        cmd_name = os.path.basename(cmd_name)
        
        # 处理带参数的情况（如：ls -la 中的 ls）
        # 已经通过 split() 处理，cmd_name 就是第一个词
        
        # 检查白名单
        if cmd_name not in ALLOWED_COMMANDS:
            return {
                'error': f'❌ 命令 "{cmd_name}" 不在白名单中',
                'reason': '为安全起见，仅允许执行预定义的命令',
                'suggestion': f'请联系管理员将 {cmd_name} 添加到白名单',
                'security_level': 'warning'
            }
    
    # 3. 执行命令（通过白名单检查）
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=workdir
        )
        
        output = result.stdout.strip()
        error = result.stderr.strip()
        
        response = {
            'command': cmd,
            'return_code': result.returncode,
            'output': output,
            'error': error,
            'success': result.returncode == 0,
            'security_check': 'passed'
        }
        
        if result.returncode == 0:
            response['result'] = f"✅ 命令执行成功\n{output if output else '(无输出)'}"
        else:
            response['result'] = f"❌ 命令执行失败 (code={result.returncode})\n错误：{error if error else '(无错误输出)'}"
        
        return response
        
    except subprocess.TimeoutExpired:
        return {'error': f'⏰ 命令执行超时 ({timeout}s)'}
    except Exception as e:
        return {'error': f'❌ 执行失败：{str(e)}'}


# ==================== 2. Git 命令扩展 ====================

def git_commit_handler(args: Dict, context: Any) -> Dict:
    """
    Git commit 命令
    
    用法：/git_commit --message "提交信息" [--all]
    
    参数:
    - message: 提交信息 (必需)
    - all: 是否自动添加所有更改（可选，默认 False）
    - workdir: 工作目录（可选）
    """
    message = args.get('message', '').strip()
    if not message:
        return {'error': '请指定提交信息，用法：/git_commit --message "提交信息"'}
    
    cmd = ['commit', '-m', message]
    
    if args.get('all', False):
        cmd.insert(1, '-a')
    
    return _run_git_command(cmd, args.get('workdir'))


def git_push_handler(args: Dict, context: Any) -> Dict:
    """
    Git push 命令
    
    用法：/git_push [--remote origin] [--branch HEAD]
    
    参数:
    - remote: 远程仓库名（可选，默认 origin）
    - branch: 分支名（可选，默认 HEAD）
    - workdir: 工作目录（可选）
    """
    remote = args.get('remote', 'origin')
    branch = args.get('branch', 'HEAD')
    
    cmd = ['push', remote, branch]
    
    return _run_git_command(cmd, args.get('workdir'))


def git_pull_handler(args: Dict, context: Any) -> Dict:
    """
    Git pull 命令
    
    用法：/git_pull [--remote origin] [--branch master]
    
    参数:
    - remote: 远程仓库名（可选，默认 origin）
    - branch: 分支名（可选，默认 master）
    - workdir: 工作目录（可选）
    """
    remote = args.get('remote', 'origin')
    branch = args.get('branch', 'master')
    
    cmd = ['pull', remote, branch]
    
    return _run_git_command(cmd, args.get('workdir'))


def git_branch_handler(args: Dict, context: Any) -> Dict:
    """
    Git branch 命令
    
    用法：/git_branch [--list] [--create branch_name] [--delete branch_name]
    
    参数:
    - list: 列出所有分支（可选）
    - create: 创建新分支（可选）
    - delete: 删除分支（可选）
    - workdir: 工作目录（可选）
    """
    cmd = ['branch']
    
    if args.get('create'):
        cmd.extend(['-b', args['create']])
    elif args.get('delete'):
        cmd.extend(['-d', args['delete']])
    elif args.get('list', True):
        cmd.append('-a')
    
    return _run_git_command(cmd, args.get('workdir'))


def git_checkout_handler(args: Dict, context: Any) -> Dict:
    """
    Git checkout 命令
    
    用法：/git_checkout --branch branch_name
    
    参数:
    - branch: 分支名（必需）
    - workdir: 工作目录（可选）
    """
    branch = args.get('branch', '').strip()
    if not branch:
        return {'error': '请指定分支名，用法：/git_checkout --branch branch_name'}
    
    cmd = ['checkout', branch]
    
    return _run_git_command(cmd, args.get('workdir'))


def _run_git_command(git_args: List[str], workdir: str = None) -> Dict:
    """执行 git 命令（共享函数）"""
    try:
        result = subprocess.run(
            ['git'] + git_args,
            capture_output=True,
            text=True,
            timeout=15,
            cwd=workdir or os.getcwd()
        )
        
        output = result.stdout.strip()
        error = result.stderr.strip()
        
        if result.returncode == 0:
            return {
                'success': True,
                'command': ' '.join(git_args),
                'output': output or '(无输出)',
                'result': f"✅ Git 命令成功\n{output if output else '(无输出)'}"
            }
        else:
            return {
                'success': False,
                'command': ' '.join(git_args),
                'error': error or 'Git 命令执行失败',
                'result': f"❌ Git 失败\n{error if error else '(无错误信息)'}"
            }
            
    except FileNotFoundError:
        return {'error': '❌ Git 未安装或不在 PATH 中'}
    except subprocess.TimeoutExpired:
        return {'error': '⏰ Git 命令执行超时'}
    except Exception as e:
        return {'error': f'❌ 执行失败：{str(e)}'}


# ==================== 3. 流式响应支持 ====================

class StreamingResponse:
    """
    流式响应生成器 - 实现打字机效果
    
    用法:
        streamer = StreamingResponse()
        for chunk in streamer.stream("这是一段很长的响应文本..."):
            print(chunk, end='', flush=True)
    """
    
    def __init__(self, chunk_size: int = 1, delay: float = 0.05):
        """
        初始化流式响应
        
        Args:
            chunk_size: 每次输出的字符数（默认 1，实现逐字效果）
            delay: 每块之间的延迟时间（秒，默认 0.05）
        """
        self.chunk_size = chunk_size
        self.delay = delay
    
    def stream(self, text: str) -> Generator[str, None, None]:
        """
        流式输出文本
        
        Args:
            text: 要输出的文本
            
        Yields:
            文本块
        """
        import time
        
        for i in range(0, len(text), self.chunk_size):
            chunk = text[i:i + self.chunk_size]
            yield chunk
            if self.delay > 0:
                time.sleep(self.delay)
    
    def stream_lines(self, text: str) -> Generator[str, None, None]:
        """
        按行流式输出
        
        Args:
            text: 要输出的文本（多行）
            
        Yields:
            每一行
        """
        import time
        
        lines = text.split('\n')
        for i, line in enumerate(lines):
            yield line + '\n'
            if self.delay > 0:
                time.sleep(self.delay * 2)  # 行间延迟稍长
    
    @staticmethod
    def format_stream_chunk(chunk: str, format_type: str = 'markdown') -> str:
        """
        格式化流式输出的块
        
        Args:
            chunk: 文本块
            format_type: 格式类型（markdown/html/plain）
            
        Returns:
            格式化后的文本块
        """
        if format_type == 'html':
            # HTML 转义
            return html.escape(chunk)
        elif format_type == 'markdown':
            # Markdown 保持原样
            return chunk
        else:
            # 纯文本
            return chunk


# ==================== 4. 会话导出格式增强 ====================

class SessionExporter:
    """
    会话导出器 - 支持多种格式
    
    用法:
        exporter = SessionExporter(session_data)
        markdown = exporter.export_to_markdown()
        html = exporter.export_to_html()
        json_str = exporter.export_to_json()
    """
    
    def __init__(self, session_data: Dict):
        """
        初始化导出器
        
        Args:
            session_data: 会话数据字典
        """
        self.session = session_data
    
    def export_to_json(self, indent: int = 2) -> str:
        """导出为 JSON 格式"""
        return json.dumps(self.session, ensure_ascii=False, indent=indent)
    
    def export_to_markdown(self) -> str:
        """导出为 Markdown 格式"""
        lines = []
        
        # 标题
        agent_type = self.session.get('agent_type', 'Unknown')
        created_at = self.session.get('created_at', 'Unknown')
        lines.append(f"# ClawX AI 会话记录\n")
        lines.append(f"**Agent**: {agent_type}")
        lines.append(f"**创建时间**: {created_at}")
        lines.append("")
        
        # 统计信息
        if 'evolution_snapshot' in self.session:
            exp = self.session['evolution_snapshot'].get('exp', 0)
            level = self.session['evolution_snapshot'].get('level', 1)
            lines.append(f"**进化等级**: Lv.{level} ({exp} EXP)")
            lines.append("")
        
        if 'tools_used' in self.session:
            tools_count = len(self.session['tools_used'])
            lines.append(f"**使用工具**: {tools_count} 次")
            lines.append("")
        
        # 对话历史
        lines.append("## 对话内容\n")
        
        messages = self.session.get('messages', [])
        for msg in messages:
            role = msg.get('role', 'unknown').upper()
            content = msg.get('content', '')
            timestamp = msg.get('timestamp', '')[:19]
            
            # 添加时间戳
            if timestamp:
                lines.append(f"`{timestamp}`\n")
            
            # 添加角色和内容
            if role == 'USER':
                lines.append(f"### 👤 用户\n")
            elif role == 'ASSISTANT':
                lines.append(f"### 🤖 {agent_type}\n")
            elif role == 'SYSTEM':
                lines.append(f"### ⚙️ 系统\n")
            else:
                lines.append(f"### {role}\n")
            
            lines.append(f"{content}\n")
            lines.append("")
        
        return '\n'.join(lines)
    
    def export_to_html(self) -> str:
        """导出为 HTML 格式"""
        agent_type = self.session.get('agent_type', 'Unknown')
        created_at = self.session.get('created_at', 'Unknown')
        
        html_parts = []
        
        # HTML 头部
        html_parts.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ClawX AI 会话记录</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .header { background: #f0f0f0; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .message { margin: 15px 0; padding: 15px; border-radius: 8px; }
        .user { background: #e3f2fd; }
        .assistant { background: #f5f5f5; }
        .system { background: #fff3e0; }
        .timestamp { color: #666; font-size: 12px; }
        .content { margin-top: 10px; white-space: pre-wrap; }
    </style>
</head>
<body>
""")
        
        # 头部信息
        html_parts.append(f"""
    <div class="header">
        <h1>ClawX AI 会话记录</h1>
        <p><strong>Agent:</strong> {agent_type}</p>
        <p><strong>创建时间:</strong> {created_at}</p>
    </div>
""")
        
        # 对话历史
        messages = self.session.get('messages', [])
        for msg in messages:
            role = msg.get('role', 'unknown').lower()
            content = html.escape(msg.get('content', ''))
            timestamp = msg.get('timestamp', '')[:19]
            
            role_class = role if role in ['user', 'assistant', 'system'] else 'assistant'
            role_name = '👤 用户' if role == 'user' else f'🤖 {agent_type}' if role == 'assistant' else '⚙️ 系统'
            
            html_parts.append(f"""
    <div class="message {role_class}">
        <div class="timestamp">{role_name} · {timestamp}</div>
        <div class="content">{content}</div>
    </div>
""")
        
        # HTML 尾部
        html_parts.append("""
</body>
</html>
""")
        
        return ''.join(html_parts)
    
    def export_to_pdf(self, output_path: str = None) -> Optional[str]:
        """
        导出为 PDF 格式（需要 weasyprint 库）
        
        Args:
            output_path: 输出文件路径（可选）
            
        Returns:
            PDF 文件路径或 None
        """
        try:
            from weasyprint import HTML
            
            html_content = self.export_to_html()
            
            if output_path is None:
                output_path = f"session_{self.session.get('id', 'export')}.pdf"
            
            HTML(string=html_content).write_pdf(output_path)
            
            return output_path
            
        except ImportError:
            print("⚠️  weasyprint 未安装，无法导出 PDF")
            print("   安装方法：pip install weasyprint")
            return None


# ==================== 5. 工具函数 ====================

def get_git_extension_commands() -> Dict[str, Dict]:
    """
    获取 Git 扩展命令的定义
    
    Returns:
        命令定义字典
    """
    return {
        'git_commit': {
            'handler': git_commit_handler,
            'description': 'Git 提交',
            'examples': ['/git_commit --message "修复 bug"']
        },
        'git_push': {
            'handler': git_push_handler,
            'description': 'Git 推送',
            'examples': ['/git_push --remote origin --branch master']
        },
        'git_pull': {
            'handler': git_pull_handler,
            'description': 'Git 拉取',
            'examples': ['/git_pull --remote origin']
        },
        'git_branch': {
            'handler': git_branch_handler,
            'description': 'Git 分支管理',
            'examples': ['/git_branch --create feature-xyz']
        },
        'git_checkout': {
            'handler': git_checkout_handler,
            'description': 'Git 切换分支',
            'examples': ['/git_checkout --branch feature-xyz']
        }
    }


def get_enhanced_bash_command() -> Dict:
    """
    获取增强的 Bash 命令定义
    
    Returns:
        命令定义
    """
    return {
        'handler': bash_command_handler_enhanced,
        'description': '执行 Bash 命令（增强安全版）',
        'examples': ['/bash --cmd "ls -la"'],
        'security_features': [
            '白名单机制',
            '危险模式检测',
            '管道命令检查'
        ]
    }


# ==================== 测试代码 ====================

if __name__ == '__main__':
    print("=" * 60)
    print("Week 3 增强功能测试")
    print("=" * 60)
    print()
    
    # 测试 1: Bash 白名单
    print("📋 测试 1: Bash 白名单")
    print("-" * 60)
    result = bash_command_handler_enhanced({'cmd': 'ls -la'}, None)
    print(f"✅ 允许的命令：{result.get('success', False)}")
    
    result = bash_command_handler_enhanced({'cmd': 'dangerous_cmd'}, None)
    print(f"❌ 禁止的命令：{'error' in result}")
    print()
    
    # 测试 2: 流式响应
    print("📋 测试 2: 流式响应")
    print("-" * 60)
    streamer = StreamingResponse(chunk_size=1, delay=0.02)
    print("流式输出示例：", end='')
    for chunk in streamer.stream("这是一段测试文本"):
        print(chunk, end='', flush=True)
    print("\n")
    
    # 测试 3: 会话导出
    print("📋 测试 3: 会话导出")
    print("-" * 60)
    test_session = {
        'id': 'test_session',
        'agent_type': 'SuXiao',
        'created_at': '2026-04-04T12:00:00',
        'messages': [
            {'role': 'user', 'content': '你好', 'timestamp': '2026-04-04T12:00:01'},
            {'role': 'assistant', 'content': '你好！有什么可以帮助你的吗？', 'timestamp': '2026-04-04T12:00:02'}
        ]
    }
    exporter = SessionExporter(test_session)
    markdown = exporter.export_to_markdown()
    print("✅ Markdown 导出成功")
    print(f"   长度：{len(markdown)} 字符")
    print()
    
    print("=" * 60)
    print("✅ 所有测试完成")
    print("=" * 60)
