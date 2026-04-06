#!/usr/bin/env python3
"""
精确集成 Week 3 功能到 clawx_integration.py
以最小化改动，确保结构完整性
"""

from pathlib import Path
import re

def integrate():
    p = Path('clawx_integration.py')
    content = p.read_text(encoding='utf-8')
    
    print("🔧 开始精确集成 Week 3...")
    
    # ============ 步骤 1: 在文件开头添加导入 ============
    if 'from week3_enhancements import' not in content:
        # 找到第一个导入语句后插入
        first_import = re.search(r'(^from\s+\w+\s+import|^import\s+\w+)', content, re.MULTILINE)
        if first_import:
            insert_pos = first_import.start()
            new_imports = '''# Week 3: 增强功能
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
            content = content[:insert_pos] + new_imports + content[insert_pos:]
            print("✅ 添加导入")
        else:
            print("❌ 找不到导入位置")
            return False
    
    # ============ 步骤 2: 在 IntelligentQueryEngine.__init__ 中增强 session_manager 和 context_manager ============
    # 找到 IntelligentQueryEngine 的 __init__
    iqe_init_pattern = r'(class IntelligentQueryEngine:.*?def __init__\(self.*?\):.*?self\.session_manager = PersistentSessionManager\(\))(.*?)(self\._initialize_llm_providers\(\))'
    
    def add_week3_iqe(match):
        before = match.group(1)
        middle = match.group(2)
        after = match.group(3)
        week3_add = '''
        # Week 3: 增强会话管理器（添加 enhanced_export 方法）
        if HAS_WEEK3:
            try:
                from week3_enhancements import SessionExporter
                # 将增强导出方法绑定到 session_manager
                def enhanced_export(self, session_id: str, format: str = 'json'):
                    session = self.get_session(session_id)
                    if not session:
                        return None
                    exporter = SessionExporter(session)
                    if format == 'json':
                        return exporter.export_to_json()
                    elif format == 'markdown':
                        return exporter.export_to_markdown()
                    elif format == 'html':
                        return exporter.export_to_html()
                    elif format == 'pdf':
                        return exporter.export_to_pdf()
                    else:
                        return self.export_session(session_id, format='json')
                # 绑定到 session_manager 实例
                self.session_manager.enhanced_export = enhanced_export.__get__(self.session_manager, type(self.session_manager))
            except Exception as e:
                print(f"⚠️  Week 3 enhanced_export 绑定失败: {e}")
        '''
        return before + middle + week3_add + after
    
    content = re.sub(iqe_init_pattern, add_week3_iqe, content, flags=re.DOTALL)
    print("✅ 增强 IntelligentQueryEngine 初始化")
    
    # ============ 步骤 3: 在 EnhancedSuXiao 的 _register_developer_commands 中添加 Week 3 命令 ============
    # 在 sessions_delete 项后添加 Week 3 命令
    week3_commands = '''
            'bash_enhanced': {'handler': self._bash_enhanced_command_wrapper, 'description': '执行 shell 命令（白名单安全版）', 'examples': ['/bash_enhanced --cmd "ls -la"']},
            'git_commit': {'handler': self._git_commit_command_wrapper, 'description': 'Git 提交', 'examples': ['/git_commit --message "提交信息"']},
            'git_push': {'handler': self._git_push_command_wrapper, 'description': 'Git 推送', 'examples': ['/git_push']},
            'git_pull': {'handler': self._git_pull_command_wrapper, 'description': 'Git 拉取', 'examples': ['/git_pull']},
            'git_branch': {'handler': self._git_branch_command_wrapper, 'description': 'Git 分支管理', 'examples': ['/git_branch --action create --name feature']},
            'git_checkout': {'handler': self._git_checkout_command_wrapper, 'description': 'Git 切换分支', 'examples': ['/git_checkout --branch main']},
            'sessions_export_json': {'handler': self._sessions_export_json_command, 'description': '导出会话为 JSON', 'examples': ['/sessions_export_json --id xxx']},
            'sessions_export_markdown': {'handler': self._sessions_export_markdown_command, 'description': '导出会话为 Markdown', 'examples': ['/sessions_export_markdown --id xxx']},
            'sessions_export_html': {'handler': self._sessions_export_html_command, 'description': '导出会话为 HTML', 'examples': ['/sessions_export_html --id xxx']},
            'sessions_export_pdf': {'handler': self._sessions_export_pdf_command, 'description': '导出会话为 PDF', 'examples': ['/sessions_export_pdf --id xxx']},
            'stream_test': {'handler': self._stream_test_command_wrapper, 'description': '测试流式响应输出', 'examples': ['/stream_test --text "Hello" --mode char']},
'''
    
    # 找到 EnhancedSuXiao 的 sessions_delete 位置
    suxiao_sessions_delete_pattern = r"('sessions_delete': \{[^}]+\}),\s*(# Week 2 会话管理命令方法)"
    def add_to_suxiao(match):
        return match.group(1) + ',\n' + week3_commands + '\n        ' + match.group(2)
    content = re.sub(suxiao_sessions_delete_pattern, add_to_suxiao, content, count=1, flags=re.DOTALL)
    print("✅ 为 EnhancedSuXiao 添加 Week 3 命令")
    
    # 同样为 EnhancedYunisi 添加
    yunisi_sessions_delete_pattern = r"('sessions_delete': \{[^}]+\}),\s*(    def _sessions_list_command\(self, args, context\):)"
    def add_to_yunisi(match):
        return match.group(1) + ',\n' + week3_commands + '\n        ' + match.group(2)
    content = re.sub(yunisi_sessions_delete_pattern, add_to_yunisi, content, count=1, flags=re.DOTALL)
    print("✅ 为 EnhancedYunisi 添加 Week 3 命令")
    
    # ============ 步骤 4: 添加缺失的包装器方法 ============
    missing_wrappers = '''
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
'''
    
    # 插入到 _sessions_delete_command 之后
    pattern = r'(    def _sessions_delete_command\(self, args, context\):.*?return.*?\n)(\n    def _register_creative_tools|    def _register_creative_commands|\nclass )'
    def insert_wrappers(match):
        return match.group(1) + missing_wrappers + '\n' + match.group(2)
    content = re.sub(pattern, insert_wrappers, content, count=1, flags=re.DOTALL)
    print("✅ 添加 Week 3 包装器方法")
    
    # 保存
    p.write_text(content, encoding='utf-8')
    print("✅ Week 3 精确集成完成")
    return True

if __name__ == '__main__':
    import sys
    sys.exit(0 if integrate() else 1)
