# -*- coding: utf-8 -*-
"""
Week 1 核心命令优化 - 新命令实现
用于扩展 ClawX 的功能覆盖
"""

import subprocess
import re
import os
import glob as glob_module
from typing import Dict, List, Any
from pathlib import Path


# ==================== 1. Bash 命令 ====================

def bash_command_handler(args: Dict, context: Any) -> Dict:
    """
    Bash 命令 - 执行 shell 命令
    
    用法: /bash --cmd "command" [--timeout 30]
    
    参数:
    - cmd: 要执行的命令 (必需)
    - timeout: 超时时间（秒，默认30）
    - workdir: 工作目录（可选，默认为当前）
    """
    cmd = args.get('cmd', '').strip()
    if not cmd:
        return {'error': '请指定要执行的命令，用法: /bash --cmd "command"'}
    
    timeout = int(args.get('timeout', 30))
    workdir = args.get('workdir', os.getcwd())
    
    # 安全检查：检查命令是否危险
    dangerous_patterns = [
        r'rm\s+-rf\s+/',
        r'dd\s+if=/dev/zero',
        r':\(\)\{:\|:&\}\(\)',  # fork bomb
        r'>\s*/dev/sd',
        r'mv\s+/\s+',
        r'chmod\s+777\s+/',
    ]
    
    for pattern in dangerous_patterns:
        if re.search(pattern, cmd):
            return {'error': f'❌ 危险命令被拒绝: 匹配模式 {pattern}'}
    
    try:
        # 执行命令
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
            'success': result.returncode == 0
        }
        
        if result.returncode == 0:
            response['result'] = f"✅ 命令执行成功\n{output if output else '(无输出)'}"
        else:
            response['result'] = f"❌ 命令执行失败 (code={result.returncode})\n错误: {error if error else '(无错误输出)'}"
        
        return response
        
    except subprocess.TimeoutExpired:
        return {'error': f'⏰ 命令执行超时 ({timeout}s)'}
    except Exception as e:
        return {'error': f'❌ 执行失败: {str(e)}'}


# ==================== 2. Git 命令集 ====================

def git_status_handler(args: Dict, context: Any) -> Dict:
    """Git status 命令"""
    return _run_git_command(['status', '--porcelain', '-b'], args.get('workdir'))


def git_diff_handler(args: Dict, context: Any) -> Dict:
    """Git diff 命令"""
    # 默认 diff 所有更改
    cmd = ['diff']
    if args.get('staged', False):
        cmd.append('--cached')
    if args.get('file'):
        cmd.append(args['file'])
    
    return _run_git_command(cmd, args.get('workdir'))


def git_log_handler(args: Dict, context: Any) -> Dict:
    """Git log 命令"""
    cmd = ['log', '--oneline', '--graph', '--all']
    
    # 限制行数
    limit = args.get('limit', 20)
    cmd.extend(['-n', str(limit)])
    
    # 筛选分支
    if args.get('branch'):
        cmd.extend([args['branch']])
    
    return _run_git_command(cmd, args.get('workdir'))


def _run_git_command(git_args: List[str], workdir: str = None) -> Dict:
    """执行 git 命令"""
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
        return {'error': f'❌ Git 错误: {str(e)}'}


# ==================== 3. Search 命令 ====================

def search_code_handler(args: Dict, context: Any) -> Dict:
    """
    代码搜索命令 - 在文件中搜索文本
    
    用法: /search --pattern "pattern" [--path "."] [--ext ".py"]
    
    参数:
    - pattern: 搜索模式 (正则或普通文本) (必需)
    - path: 搜索路径（默认当前目录）
    - ext: 文件扩展名过滤（如 .py, .js, .md）
    - regex: 是否使用正则（默认 False）
    - max_results: 最大结果数（默认 50）
    """
    pattern = args.get('pattern', '').strip()
    if not pattern:
        return {'error': '请指定搜索模式，用法: /search --pattern "text"'}
    
    search_path = args.get('path', os.getcwd())
    file_ext = args.get('ext', '')
    use_regex = args.get('regex', False)
    max_results = int(args.get('max_results', 50))
    
    results = []
    pattern_re = re.compile(pattern) if use_regex else None
    
    try:
        # 构建文件列表
        if file_ext:
            files = list(Path(search_path).rglob(f"*{file_ext}"))
        else:
            files = list(Path(search_path).rglob("*"))
            files = [f for f in files if f.is_file()]
        
        # 限制搜索的代码文件类型
        code_extensions = {'.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', 
                          '.go', '.rs', '.rb', '.php', '.html', '.css', '.scss',
                          '.md', '.txt', '.json', '.yaml', '.yml', '.toml'}
        files = [f for f in files if f.suffix in code_extensions or not file_ext]
        
        # 执行搜索
        for file_path in files:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                    
                for line_num, line in enumerate(lines, 1):
                    match = False
                    if use_regex:
                        if pattern_re.search(line):
                            match = True
                    else:
                        if pattern.lower() in line.lower():
                            match = True
                    
                    if match:
                        results.append({
                            'file': str(file_path.relative_to(search_path) 
                                       if search_path in str(file_path) else file_path),
                            'line': line_num,
                            'content': line.strip()
                        })
                        
                        if len(results) >= max_results:
                            break
                            
            except (IOError, PermissionError, UnicodeDecodeError):
                continue
            
            if len(results) >= max_results:
                break
        
        # 格式化输出
        if results:
            output_lines = [f"🔍 找到 {len(results)} 个匹配 (显示前{max_results}个):\n"]
            for r in results:
                output_lines.append(f"{r['file']}:{r['line']}: {r['content']}")
            
            return {
                'success': True,
                'count': len(results),
                'results': results,
                'result': '\n'.join(output_lines)
            }
        else:
            return {
                'success': True,
                'count': 0,
                'result': f"😔 未找到匹配 '{pattern}' 的结果"
            }
            
    except Exception as e:
        return {'error': f'❌ 搜索失败: {str(e)}'}


def find_files_handler(args: Dict, context: Any) -> Dict:
    """
    文件查找命令 - 使用通配符查找文件
    
    用法: /find --pattern "*.py" [--path "."] [--type "file"]
    
    参数:
    - pattern: 通配符模式 (必需，如 *.py)
    - path: 搜索路径（默认当前目录）
    - type: 类型 (file/dir/all)
    - max_results: 最大结果数（默认 100）
    """
    pattern = args.get('pattern', '').strip()
    if not pattern:
        return {'error': '请指定搜索模式，用法: /find --pattern "*.py"'}
    
    search_path = args.get('path', os.getcwd())
    file_type = args.get('type', 'file')  # file, dir, all
    max_results = int(args.get('max_results', 100))
    
    try:
        path_obj = Path(search_path)
        
        # 使用 glob 匹配
        if file_type == 'file':
            matches = [p for p in path_obj.rglob(pattern) if p.is_file()][:max_results]
        elif file_type == 'dir':
            matches = [p for p in path_obj.rglob(pattern) if p.is_dir()][:max_results]
        else:
            matches = list(path_obj.rglob(pattern))[:max_results]
        
        # 格式化结果
        if matches:
            relative_paths = []
            for m in matches:
                try:
                    rel = m.relative_to(search_path) if search_path in str(m) else m
                    relative_paths.append(str(rel))
                except ValueError:
                    relative_paths.append(str(m))
            
            return {
                'success': True,
                'count': len(matches),
                'results': relative_paths,
                'result': f"📁 找到 {len(matches)} 个匹配:\n" + "\n".join(f"  • {p}" for p in relative_paths[:50])
            }
        else:
            return {
                'success': True,
                'count': 0,
                'result': f"😔 未找到匹配 '{pattern}' 的文件"
            }
            
    except Exception as e:
        return {'error': f'❌ 查找失败: {str(e)}'}


# ==================== 4. 增强 Read 命令 ====================

def read_files_handler(args: Dict, context: Any) -> Dict:
    """
    增强的 Read 命令 - 支持通配符和多文件
    
    用法: /read --files "file1.py" "file2.js" [--pattern "*.py"]
    
    参数:
    - files: 指定的文件列表（可选，与 pattern 二选一）
    - pattern: 通配符模式（如 *.py, src/*.js）
    - path: 基础路径（默认当前目录）
    - limit: 每个文件的最大行数（默认 200）
    - show_line_numbers: 是否显示行号（默认 true）
    """
    files_spec = args.get('files', [])
    pattern = args.get('pattern', '')
    base_path = args.get('path', os.getcwd())
    limit = int(args.get('limit', 200))
    show_line_numbers = args.get('show_line_numbers', True)
    
    # 参数校验
    if not files_spec and not pattern:
        return {'error': '请指定 files 或 pattern 参数'}
    
    try:
        # 获取文件列表
        file_paths = []
        
        if files_spec:
            # 直接指定的文件
            for f in files_spec if isinstance(files_spec, list) else [files_spec]:
                file_path = Path(base_path) / f
                if file_path.exists() and file_path.is_file():
                    file_paths.append(file_path)
                else:
                    return {'error': f'❌ 文件不存在: {f}'}
        else:
            # 通配符匹配
            path_obj = Path(base_path)
            matches = list(path_obj.rglob(pattern))
            file_paths = [m for m in matches if m.is_file()]
        
        if not file_paths:
            return {'error': '❌ 未找到任何匹配的文件'}
        
        # 读取文件内容
        results = []
        total_lines = 0
        
        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                
                # 限制行数
                if limit > 0 and len(lines) > limit:
                    lines = lines[:limit]
                    truncated = True
                else:
                    truncated = False
                
                total_lines += len(lines)
                
                results.append({
                    'file': str(file_path.relative_to(base_path) 
                               if base_path in str(file_path) else file_path),
                    'lines': len(lines),
                    'truncated': truncated,
                    'content': lines
                })
                
            except Exception as e:
                results.append({
                    'file': str(file_path),
                    'error': str(e)
                })
        
        # 构建返回结果
        output_parts = []
        for r in results:
            if 'error' in r:
                output_parts.append(f"❌ 读取失败 {r['file']}: {r['error']}")
            else:
                output_parts.append(f"\n📄 {r['file']} ({r['lines']} 行{' [已截断]' if r['truncated'] else ''}):")
                output_parts.append("=" * 60)
                
                if show_line_numbers:
                    for i, line in enumerate(r['content'], 1):
                        output_parts.append(f"{i:4d} | {line.rstrip()}")
                else:
                    output_parts.extend(line.rstrip() for line in r['content'])
                
                if r['truncated']:
                    output_parts.append(f"... (仅显示前 {limit} 行)")
        
        return {
            'success': True,
            'files_read': len([r for r in results if 'error' not in r]),
            'total_lines': total_lines,
            'result': '\n'.join(output_parts),
            'raw_results': results
        }
        
    except Exception as e:
        return {'error': f'❌ 读取失败: {str(e)}'}


# ==================== 5. 成本追踪器 ====================

class CostTracker:
    """成本追踪器 - 统计 Token 使用和费用"""
    
    # 公开价格（USD / 1K tokens）基于 2024 年价格
    PRICING = {
        # Claude 系列
        'claude-3-opus-20240229': {'input': 0.015, 'output': 0.075},
        'claude-3-5-sonnet-20241022': {'input': 0.003, 'output': 0.015},
        'claude-3-sonnet-20240229': {'input': 0.003, 'output': 0.015},
        'claude-3-haiku-20240307': {'input': 0.00025, 'output': 0.00125},
        'claude-2.1': {'input': 0.008, 'output': 0.024},
        'claude-2.0': {'input': 0.008, 'output': 0.024},
        'claude-instant-1.2': {'input': 0.008, 'output': 0.024},
        
        # OpenAI 系列
        'gpt-4': {'input': 0.03, 'output': 0.06},
        'gpt-4-turbo-preview': {'input': 0.01, 'output': 0.03},
        'gpt-4-1106-preview': {'input': 0.01, 'output': 0.03},
        'gpt-3.5-turbo': {'input': 0.0005, 'output': 0.0015},
        
        # 其他（默认值）
        'default': {'input': 0.01, 'output': 0.03}
    }
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """重置统计"""
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_cost = 0.0
        self.call_count = 0
        self.model_usage = {}
    
    def track(self, model: str, input_tokens: int, output_tokens: int):
        """追踪一次调用的使用情况"""
        self.call_count += 1
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens
        
        # 获取定价
        pricing = self.PRICING.get(model, self.PRICING['default'])
        cost = (input_tokens / 1000) * pricing['input'] + (output_tokens / 1000) * pricing['output']
        self.total_cost += cost
        
        # 模型使用统计
        if model not in self.model_usage:
            self.model_usage[model] = {
                'calls': 0,
                'input_tokens': 0,
                'output_tokens': 0,
                'cost': 0.0
            }
        
        stats = self.model_usage[model]
        stats['calls'] += 1
        stats['input_tokens'] += input_tokens
        stats['output_tokens'] += output_tokens
        stats['cost'] += cost
    
    def get_summary(self) -> Dict:
        """获取统计摘要"""
        total_tokens = self.total_input_tokens + self.total_output_tokens
        
        return {
            'call_count': self.call_count,
            'total_tokens': total_tokens,
            'input_tokens': self.total_input_tokens,
            'output_tokens': self.total_output_tokens,
            'total_cost': round(self.total_cost, 6),
            'total_cost_display': f"${self.total_cost:.4f}",
            'model_usage': self.model_usage,
            'avg_input_per_call': self.total_input_tokens // self.call_count if self.call_count > 0 else 0,
            'avg_output_per_call': self.total_output_tokens // self.call_count if self.call_count > 0 else 0
        }
    
    def get_detailed_report(self) -> str:
        """获取详细的文本报告"""
        summary = self.get_summary()
        
        report = [
            "💰 成本追踪报告",
            "=" * 50,
            f"总调用次数: {summary['call_count']}",
            f"总 tokens: {summary['total_tokens']:,}",
            f"  - 输入: {summary['input_tokens']:,}",
            f"  - 输出: {summary['output_tokens']:,}",
            f"总成本: {summary['total_cost_display']}",
            "",
            "按模型统计:",
        ]
        
        for model, stats in summary['model_usage'].items():
            report.append(f"\n  {model}:")
            report.append(f"    调用: {stats['calls']} 次")
            report.append(f"    Tokens: {stats['input_tokens']:,} → {stats['output_tokens']:,}")
            report.append(f"    成本: ${stats['cost']:.4f}")
        
        report.extend([
            "",
            f"平均每调用:",
            f"  输入 tokens: {summary['avg_input_per_call']:,}",
            f"  输出 tokens: {summary['avg_output_per_call']:,}"
        ])
        
        return "\n".join(report)


def cost_tracker_command_handler(args: Dict, context: Any) -> Dict:
    """
    成本追踪命令 - 显示 Token 使用和费用统计
    
    用法: /cost [--reset]
    
    参数:
    - reset: 是否重置统计（默认 false）
    """
    reset = args.get('reset', False)
    
    # 获取追踪器实例
    tracker = context.get('cost_tracker') if context else None
    if not tracker:
        return {'error': '❌ 成本追踪器未初始化'}
    
    if reset:
        tracker.reset()
        return {'result': '✅ 成本统计已重置'}
    
    summary = tracker.get_summary()
    
    result_lines = [
        "💰 当前会话成本统计",
        "=" * 50,
        f"总调用: {summary['call_count']} 次",
        f"总 tokens: {summary['total_tokens']:,}",
        f"  - 输入: {summary['input_tokens']:,}",
        f"  - 输出: {summary['output_tokens']:,}",
        f"总成本: {summary['total_cost_display']}",
        "",
        "💡 提示: 价格基于公开定价估算，实际费用可能因 API 变化而异"
    ]
    
    if summary['model_usage']:
        result_lines.extend([
            "",
            "模型使用:"
        ])
        for model, stats in summary['model_usage'].items():
            result_lines.append(f"  {model}: {stats['calls']}次 (${stats['cost']:.4f})")
    
    return {'result': '\n'.join(result_lines), 'summary': summary}


# ==================== 导出所有命令 ====================

def get_week1_commands():
    """获取 Week 1 新增的命令定义"""
    return {
        # Bash 命令
        'bash': {
            'handler': bash_command_handler,
            'description': '执行 shell 命令（支持超时和目录参数）',
            'examples': ['/bash --cmd "ls -la"', '/bash --cmd "pwd" --workdir "/home"']
        },
        
        # Git 命令
        'git': {
            'handler': git_status_handler,  # 默认 git status，实际需要路由
            'description': 'Git 操作（status, diff, log）',
            'examples': ['/git status', '/git diff --staged', '/git log --limit 30']
        },
        'git_status': {
            'handler': git_status_handler,
            'description': '查看 Git 仓库状态',
            'examples': ['/git_status']
        },
        'git_diff': {
            'handler': git_diff_handler,
            'description': '查看 Git 差异',
            'examples': ['/git_diff --staged', '/git_diff --file "main.py"']
        },
        'git_log': {
            'handler': git_log_handler,
            'description': '查看 Git 提交历史',
            'examples': ['/git_log --limit 20', '/git_log --branch "main"']
        },
        
        # Search 命令
        'search': {
            'handler': search_code_handler,
            'description': '在代码文件中搜索文本（支持正则）',
            'examples': ['/search --pattern "TODO"', '/search --pattern "class.*:" --ext ".py"']
        },
        'find': {
            'handler': find_files_handler,
            'description': '查找文件（通配符匹配）',
            'examples': ['/find --pattern "*.py"', '/find --pattern "test_*" --type "file"']
        },
        
        # 增强 Read
        'read_files': {
            'handler': read_files_handler,
            'description': '读取多个文件（支持通配符）',
            'examples': ['/read_files --files "main.py" "utils.py"', '/read_files --pattern "*.md"']
        },
        
        # 成本追踪
        'cost': {
            'handler': cost_tracker_command_handler,
            'description': '显示 Token 使用和费用统计',
            'examples': ['/cost', '/cost --reset']
        }
    }
