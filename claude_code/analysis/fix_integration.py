#!/usr/bin/env python3
"""
完全重建 clawx_integration.py 的 EnhancedSuXiao 和 EnhancedYunisi 类
确保 Week 1-3 功能完整集成
"""

from pathlib import Path
import re

def main():
    p = Path('clawx_integration.py')
    content = p.read_text(encoding='utf-8')

    # ============ 第1步: 删除重复的类定义 ============
    print("🧹 清理重复类定义...")
    # 查找所有类定义行
    class_lines = []
    for i, line in enumerate(content.splitlines()):
        if line.startswith('class '):
            class_lines.append((i, line.strip()))

    # 找出重复的 EnhancedSuXiao 和 EnhancedYunisi
    # 只保留第一个定义，删除后续重复
    lines = content.splitlines(keepends=True)
    to_delete = []

    seen_classes = set()
    current_class_start = None
    for i, line in enumerate(lines):
        if line.startswith('class '):
            class_name = line.split('(')[0].split(':')[0].replace('class ', '').strip()
            if class_name in seen_classes:
                # 标记这个重复类为删除
                to_delete.append(i)
                print(f"  发现重复类: {class_name} (行 {i+1})")
            else:
                seen_classes.add(class_name)
                current_class_start = i

    if to_delete:
        for i in sorted(to_delete, reverse=True):
            del lines[i]
        content = ''.join(lines)
        print(f"  删除了 {len(to_delete)} 个重复类定义")
    else:
        print("  未发现重复类定义")

    # 重新写入
    p.write_text(content, encoding='utf-8')
    content = p.read_text(encoding='utf-8')  # 重新加载

    # ============ 第2步: 确保 HAS_WEEK3 标志存在 ============
    print("🔧 添加 Week 3 导入标志...")
    if 'HAS_WEEK3' not in content:
        # 在第一个 import 之后添加
        first_import = re.search(r'^(from\s+\w+\s+import|^import\s+\w+)', content, re.MULTILINE)
        if first_import:
            new_imports = '''
# Week 3: 增强功能模块
try:
    from week3_enhancements import (
        bash_command_handler_enhanced,
        git_commit_handler,
        git_push_handler,
        git_pull_handler,
        git_branch_handler,
        git_checkout_handler,
        StreamingResponse,
        SessionExporter
    )
    HAS_WEEK3 = True
except ImportError:
    HAS_WEEK3 = False
    print("⚠️  Week 3 模块未找到，增强功能不可用\\n")

'''
            content = content[:first_import.start()] + new_imports + content[first_import.start():]
            p.write_text(content, encoding='utf-8')
            print("  已添加 Week 3 导入")
        else:
            print("  ⚠️  未找到导入位置")

    # ============ 第3步: 重建 EnhancedSuXiao 的命令注册方法 ============
    print("🛠️  重建 EnhancedSuXiao 方法...")

    # 完整的命令注册方法（包含 Week 1-3）
    suxiao_dev_commands = '''    def _register_developer_commands(self):
        """注册苏晓的技术命令（基础技术 + Week 1-3 所有命令）"""
        commands = {
            # 基础技术命令 (P0-P2)
            'analyze_code': {'handler': self._analyze_code_command, 'description': '分析代码', 'examples': ['analyze_code --code "def f(): pass"']},
            'optimize_performance': {'handler': self._optimize_performance_command, 'description': '优化性能', 'examples': ['optimize_performance']},
            'debug_issue': {'handler': self._debug_issue_command, 'description': '调试问题', 'examples': ['debug_issue --error "error"']},
            'system_status': {'handler': self._system_status_command, 'description': '查看系统状态', 'examples': ['system_status']},
            'learn_topic': {'handler': self._learn_topic_command, 'description': '学习主题', 'examples': ['learn_topic --topic "topic"']},

            # Week 1: 核心命令
            'bash': {'handler': self._bash_command_wrapper, 'description': '执行 shell 命令', 'examples': ['/bash --cmd "ls -la"']},
            'git_status': {'handler': self._git_status_command_wrapper, 'description': '查看 Git 仓库状态', 'examples': ['/git_status']},
            'git_diff': {'handler': self._git_diff_command_wrapper, 'description': '查看 Git 差异', 'examples': ['/git_diff']},
            'git_log': {'handler': self._git_log_command_wrapper, 'description': '查看 Git 提交历史', 'examples': ['/git_log']},
            'search': {'handler': self._search_command_wrapper, 'description': '在文件中搜索文本', 'examples': ['/search --pattern "text"']},
            'find': {'handler': self._find_files_command_wrapper, 'description': '查找文件（通配符）', 'examples': ['/find --pattern "*.py"']},
            'read_files': {'handler': self._read_files_command_wrapper, 'description': '读取多个文件', 'examples': ['/read_files --pattern "*.*"']},
            'cost': {'handler': self._cost_command_wrapper, 'description': '显示 Token 使用和费用', 'examples': ['/cost']},

            # Week 2: 会话管理命令
            'sessions': {'handler': self._sessions_list_command, 'description': '列出所有会话', 'examples': ['/sessions']},
            'sessions_export': {'handler': self._sessions_export_command, 'description': '导出会话', 'examples': ['/sessions_export --id xxx']},
            'sessions_restore': {'handler': self._sessions_restore_command, 'description': '恢复会话', 'examples': ['/sessions_restore --id xxx']},
            'sessions_delete': {'handler': self._sessions_delete_command, 'description': '删除会话', 'examples': ['/sessions_delete --id xxx']},

            # Week 3: 增强功能
            'bash_enhanced': {'handler': self._bash_enhanced_command_wrapper, 'description': '执行 shell 命令（白名单安全版）', 'examples': ['/bash_enhanced --cmd "ls -la"']},
            'git_commit': {'handler': self._git_commit_command_wrapper, 'description': 'Git 提交', 'examples': ['/git_commit --message "提交信息"']},
            'git_push': {'handler': self._git_push_command_wrapper, 'description': 'Git 推送', 'examples': ['/git_push']},
            'git_pull': {'handler': self._git_pull_command_wrapper, 'description': 'Git 拉取', 'examples': ['/git_pull']},
            'git_branch': {'handler': self._git_branch_command_wrapper, 'description': 'Git 分支管理', 'examples': ['/git_branch']},
            'git_checkout': {'handler': self._git_checkout_command_wrapper, 'description': 'Git 切换分支', 'examples': ['/git_checkout --branch main']},
            'sessions_export_json': {'handler': self._sessions_export_json_command, 'description': '导出会话为 JSON', 'examples': ['/sessions_export_json --id xxx']},
            'sessions_export_markdown': {'handler': self._sessions_export_markdown_command, 'description': '导出会话为 Markdown', 'examples': ['/sessions_export_markdown --id xxx']},
            'sessions_export_html': {'handler': self._sessions_export_html_command, 'description': '导出会话为 HTML', 'examples': ['/sessions_export_html --id xxx']},
            'sessions_export_pdf': {'handler': self._sessions_export_pdf_command, 'description': '导出会话为 PDF', 'examples': ['/sessions_export_pdf --id xxx']},
            'stream_test': {'handler': self._stream_test_command_wrapper, 'description': '测试流式响应输出', 'examples': ['/stream_test --text "Hello" --mode char']}
        }
        for name, info in commands.items():
            self.command_system.register_command(name, info['handler'])'''

    # 替换 EnhancedSuXiao 的 _register_developer_commands
    pattern = r'(    def _register_developer_commands\(self\):)(.*?)(?=\n    def |\nclass |\Z)'
    content = re.sub(pattern, suxiao_dev_commands, content, count=1, flags=re.DOTALL)
    print("  已重建 _register_developer_commands")

    # 添加缺失的 Week 3 包装器方法到 EnhancedSuXiao
    # 找到 _sessions_delete_command 之后
    wrappers = '''
    def _bash_enhanced_command_wrapper(self, args, context):
        """Bash 命令（白名单安全版）(Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import bash_command_handler_enhanced
            return bash_command_handler_enhanced(args, context)
        else:
            from week1_optimizations import bash_command_handler
            return bash_command_handler(args, context)

    def _sessions_export_json_command(self, args, context):
        """导出会话为 JSON (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_json()
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 JSON: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_markdown_command(self, args, context):
        """导出会话为 Markdown (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_markdown()
            filename = f"session_{session_id[:16]}.md"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 Markdown: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_html_command(self, args, context):
        """导出会话为 HTML (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_html()
            filename = f"session_{session_id[:16]}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 HTML: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_pdf_command(self, args, context):
        """导出会话为 PDF (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            output_path = exporter.export_to_pdf()
            if output_path:
                return {'result': f'✅ 会话已导出为 PDF: {output_path}'}
            else:
                return {'error': 'PDF 导出失败 (weasyprint 未安装)'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _stream_test_command_wrapper(self, args, context):
        """流式响应测试 (Week 3)"""
        text = args.get('text', 'Hello World')
        mode = args.get('mode', 'char')
        if not HAS_WEEK3:
            return {'error': 'Week 3 流式模块未加载'}
        try:
            streamer = StreamingResponse(chunk_size=10, delay=0.01)
            chunks = []
            if mode == 'char':
                for chunk in streamer.stream_text(text, mode='char'):
                    chunks.append(chunk)
            else:
                for chunk in streamer.stream_text(text, mode='line'):
                    chunks.append(chunk)
            full_text = ''.join(chunks)
            return {'result': f'✅ 流式输出完成（{len(chunks)} 块）', 'chunks': len(chunks), 'full_text': full_text}
        except Exception as e:
            return {'error': f'流式测试失败: {str(e)}'}

    def _git_commit_command_wrapper(self, args, context):
        """Git commit 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_commit_handler
            return git_commit_handler(args, context)
        return {'error': 'Git commit 命令不可用'}

    def _git_push_command_wrapper(self, args, context):
        """Git push 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_push_handler
            return git_push_handler(args, context)
        return {'error': 'Git push 命令不可用'}

    def _git_pull_command_wrapper(self, args, context):
        """Git pull 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_pull_handler
            return git_pull_handler(args, context)
        return {'error': 'Git pull 命令不可用'}

    def _git_branch_command_wrapper(self, args, context):
        """Git branch 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_branch_handler
            return git_branch_handler(args, context)
        return {'error': 'Git branch 命令不可用'}

    def _git_checkout_command_wrapper(self, args, context):
        """Git checkout 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_checkout_handler
            return git_checkout_handler(args, context)
        return {'error': 'Git checkout 命令不可用'}
'''

    # 插入到 _sessions_delete_command 之后
    pattern = r'(    def _sessions_delete_command\(self, args, context\):.*?return.*?\n)(\n    def _register_creative_tools|\n    def _register_creative_commands|\nclass )'
    content = re.sub(pattern, r'\1' + wrappers + '\n\2', content, count=1, flags=re.DOTALL)
    print("  已添加 Week 3 包装器方法")

    # ============ 第4步: 同样为 EnhancedYunisi 添加 ============
    print("🛠️  重建 EnhancedYunisi...")

    # 确保 Yunisi 有所有基础命令方法
    # Yunisi 使用不同的基础命令，但 Week 1-3 命令相同

    # 替换 _register_creative_commands
    yunisi_creative_commands = '''    def _register_creative_commands(self):
        """注册尤妮丝的创意命令（基础创意 + Week 1-3 所有命令）"""
        commands = {
            # 基础创意命令 (P0-P2)
            'generate_design': {'handler': self._generate_design_command, 'description': '生成设计方案', 'examples': ['generate_design --requirements "style"']},
            'analyze_ux': {'handler': self._analyze_ux_command, 'description': '分析用户体验', 'examples': ['analyze_ux --interface "ui"']},
            'brainstorm_ideas': {'handler': self._brainstorm_ideas_command, 'description': '头脑风暴', 'examples': ['brainstorm_ideas --topic "topic"']},
            'suggest_colors': {'handler': self._suggest_colors_command, 'description': '推荐配色方案', 'examples': ['suggest_colors --style "style"']},
            'learn_design': {'handler': self._learn_design_command, 'description': '学习设计知识', 'examples': ['learn_design --topic "topic"']},

            # Week 1: 核心命令（与苏晓相同）
            'bash': {'handler': self._bash_command_wrapper, 'description': '执行 shell 命令', 'examples': ['/bash --cmd "ls -la"']},
            'git_status': {'handler': self._git_status_command_wrapper, 'description': '查看 Git 仓库状态', 'examples': ['/git_status']},
            'git_diff': {'handler': self._git_diff_command_wrapper, 'description': '查看 Git 差异', 'examples': ['/git_diff']},
            'git_log': {'handler': self._git_log_command_wrapper, 'description': '查看 Git 提交历史', 'examples': ['/git_log']},
            'search': {'handler': self._search_command_wrapper, 'description': '在文件中搜索文本', 'examples': ['/search --pattern "text"']},
            'find': {'handler': self._find_files_command_wrapper, 'description': '查找文件（通配符）', 'examples': ['/find --pattern "*.py"']},
            'read_files': {'handler': self._read_files_command_wrapper, 'description': '读取多个文件', 'examples': ['/read_files --pattern "*.*"']},
            'cost': {'handler': self._cost_command_wrapper, 'description': '显示 Token 使用和费用', 'examples': ['/cost']},

            # Week 2: 会话管理命令
            'sessions': {'handler': self._sessions_list_command, 'description': '列出所有会话', 'examples': ['/sessions']},
            'sessions_export': {'handler': self._sessions_export_command, 'description': '导出会话', 'examples': ['/sessions_export --id xxx']},
            'sessions_restore': {'handler': self._sessions_restore_command, 'description': '恢复会话', 'examples': ['/sessions_restore --id xxx']},
            'sessions_delete': {'handler': self._sessions_delete_command, 'description': '删除会话', 'examples': ['/sessions_delete --id xxx']},

            # Week 3: 增强功能（与苏晓相同）
            'bash_enhanced': {'handler': self._bash_enhanced_command_wrapper, 'description': '执行 shell 命令（白名单安全版）', 'examples': ['/bash_enhanced --cmd "ls -la"']},
            'git_commit': {'handler': self._git_commit_command_wrapper, 'description': 'Git 提交', 'examples': ['/git_commit --message "提交信息"']},
            'git_push': {'handler': self._git_push_command_wrapper, 'description': 'Git 推送', 'examples': ['/git_push']},
            'git_pull': {'handler': self._git_pull_command_wrapper, 'description': 'Git 拉取', 'examples': ['/git_pull']},
            'git_branch': {'handler': self._git_branch_command_wrapper, 'description': 'Git 分支管理', 'examples': ['/git_branch']},
            'git_checkout': {'handler': self._git_checkout_command_wrapper, 'description': 'Git 切换分支', 'examples': ['/git_checkout --branch main']},
            'sessions_export_json': {'handler': self._sessions_export_json_command, 'description': '导出会话为 JSON', 'examples': ['/sessions_export_json --id xxx']},
            'sessions_export_markdown': {'handler': self._sessions_export_markdown_command, 'description': '导出会话为 Markdown', 'examples': ['/sessions_export_markdown --id xxx']},
            'sessions_export_html': {'handler': self._sessions_export_html_command, 'description': '导出会话为 HTML', 'examples': ['/sessions_export_html --id xxx']},
            'sessions_export_pdf': {'handler': self._sessions_export_pdf_command, 'description': '导出会话为 PDF', 'examples': ['/sessions_export_pdf --id xxx']},
            'stream_test': {'handler': self._stream_test_command_wrapper, 'description': '测试流式响应输出', 'examples': ['/stream_test --text "Hello" --mode char']}
        }
        for name, info in commands.items():
            self.command_system.register_command(name, info['handler'])'''

    content = re.sub(r'(    def _register_creative_commands\(self\):)(.*?)(?=\n    def |\nclass |\Z)', yunisi_creative_commands, content, count=1, flags=re.DOTALL)
    print("  已重建 _register_creative_commands")

    # 为 Yunisi 添加相同的包装器方法（Xiao 已经添加，Yunisi 也需要有）
    # 找到 Yunisi 的 _sessions_delete_command 之后插入（第二个 appearances）
    pattern_yunisi = r'(    def _sessions_delete_command\(self, args, context\):.*?return.*?\n)(\n    def _register_creative_tools|\nclass )'
    # 只替换第2个匹配（Yunisi 的）
    matches = list(re.finditer(pattern_yunisi, content, re.DOTALL))
    if len(matches) >= 2:
        # 第二个 match 是 Yunisi
        m = matches[1]
        content = content[:m.end(1)] + wrappers + '\n' + content[m.start(2):]
        print("  已为 EnhancedYunisi 添加 Week 3 包装器")
    else:
        print("  ⚠️  未找到第二个 _sessions_delete_command，可能 Yunisi 包装器已存在或位置不同")

    # ============ 第5步: 保存并验证 ============
    p.write_text(content, encoding='utf-8')
    print("✅ 所有修复已应用")
    return True

if __name__ == '__main__':
    import sys
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
