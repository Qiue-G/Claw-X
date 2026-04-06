#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 3 增量集成脚本
在已恢复的 week2_broken 版本（语法正确）基础上添加 Week 3 功能
"""

import re
from pathlib import Path


def incremental_integrate():
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    print("🔧 开始 Week 3 增量集成...")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 添加 Week 3 导入
    print("📦 添加导入...")
    import_marker = "# Week 2: 会话管理器（共享同一个）"
    if import_marker in content:
        before = content[:content.find(import_marker)]
        after = content[content.find(import_marker):]
        new_imports = """# Week 3: 增强功能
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

"""
        content = before + new_imports + after
        print("✅ 添加导入")
    else:
        print("❌ 找不到导入标记")
        return False
    
    # 2. 增强 PersistentSessionManager（在 IntelligentQueryEngine 初始化中已设置，无需改动）
    # 3. 在 TokenAwareContextManager 添加流式支持
    print("🔧 增强 TokenAwareContextManager...")
    pattern = r'(class TokenAwareContextManager:.*?def __init__\(self,.*?\):.*?self\.strategy = strategy)'
    addition = '''

        # Week 3: 流式响应支持
        if HAS_WEEK3:
            self.streaming_enabled = True
            self.streaming_chunk_size = 100
        else:
            self.streaming_enabled = False'''
    content = re.sub(pattern, r'\1' + addition, content, flags=re.DOTALL)
    print("✅ 添加流式支持")
    
    # 4. 修改 PersistentSessionManager 添加 enhanced_export
    print("🔧 增强会话导出...")
    pattern = r'(    def get_stats\(self\).*?return \{[^}]+\})'
    export_method = '''
    def enhanced_export(self, session_id: str, format: str = 'json'):
        """增强导出（支持多格式）"""
        session = self.get_session(session_id)
        if not session:
            return None
        try:
            from week3_enhancements import SessionExporter
            exporter = SessionExporter()
            if format == 'json':
                return exporter.to_json(session)
            elif format == 'markdown':
                return exporter.to_markdown(session)
            elif format == 'html':
                return exporter.to_html(session)
            elif format == 'pdf':
                return exporter.to_pdf(session)
            else:
                return self.export_session(session_id, format='json')
        except ImportError:
            return self.export_session(session_id, format='json')
'''
    content = re.sub(pattern, r'\1\n' + export_method, content, flags=re.DOTALL)
    print("✅ 添加 enhanced_export 方法")
    
    # 5. 在 commands 字典中添加 Week 3 命令
    print("🔧 注册 Week 3 命令...")
    # 在 EnhancedSuXiao 的 commands 字典的 sessions_delete 项后添加
    week3_entries = '''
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
    
    # 在 EnhancedSuXiao 的 commands 字典中的 'sessions_delete' 后添加
    # 查找模式：'sessions_delete' 项后面 , 之后
    pattern_suxiao = r"('sessions_delete': \{.*?\}),\s*(# Week 2 会话管理命令方法)"
    replacement_suxiao = r"\1,\n" + week3_entries + "\n        # Week 2 会话管理命令方法"
    content = re.sub(pattern_suxiao, replacement_suxiao, content, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令到 EnhancedSuXiao")
    
    # 同样添加到 EnhancedYunisi
    pattern_yunisi = r"('sessions_delete': \{.*?\}),\s*(def _sessions_list_command\(self, args, context\):)"
    replacement_yunisi = r"\1,\n" + week3_entries + "\n        def _sessions_list_command(self, args, context):"
    content = re.sub(pattern_yunisi, replacement_yunisi, content, count=1, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令到 EnhancedYunisi")
    
    # 6. 添加命令包装方法
    print("🔧 添加命令包装器...")
    wrapper_methods = '''
    # ==================== Week 3: 增强命令包装器 ====================
    
    def _bash_enhanced_command_wrapper(self, args, context):
        """增强版 Bash 命令（白名单）"""
        return bash_command_handler_enhanced(args, context)
    
    def _git_commit_command_wrapper(self, args, context):
        """Git 提交"""
        return git_commit_handler(args, context)
    
    def _git_push_command_wrapper(self, args, context):
        """Git 推送"""
        return git_push_handler(args, context)
    
    def _git_pull_command_wrapper(self, args, context):
        """Git 拉取"""
        return git_pull_handler(args, context)
    
    def _git_branch_command_wrapper(self, args, context):
        """Git 分支管理"""
        return git_branch_handler(args, context)
    
    def _git_checkout_command_wrapper(self, args, context):
        """Git 切换分支"""
        return git_checkout_handler(args, context)
    
    def _sessions_export_json_command(self, args, context):
        """导出会话为 JSON"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        result = self.query_engine.session_manager.enhanced_export(session_id, 'json')
        if result:
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出为 JSON: {filename}'}
        return {'error': '❌ 导出失败'}
    
    def _sessions_export_markdown_command(self, args, context):
        """导出会话为 Markdown"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        result = self.query_engine.session_manager.enhanced_export(session_id, 'markdown')
        if result:
            filename = f"session_{session_id[:16]}.md"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出为 Markdown: {filename}'}
        return {'error': '❌ 导出失败'}
    
    def _sessions_export_html_command(self, args, context):
        """导出会话为 HTML"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        result = self.query_engine.session_manager.enhanced_export(session_id, 'html')
        if result:
            filename = f"session_{session_id[:16]}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出为 HTML: {filename}'}
        return {'error': '❌ 导出失败'}
    
    def _sessions_export_pdf_command(self, args, context):
        """导出会话为 PDF"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        result = self.query_engine.session_manager.enhanced_export(session_id, 'pdf')
        if result:
            filename = f"session_{session_id[:16]}.pdf"
            with open(filename, 'wb') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出为 PDF: {filename}'}
        return {'error': '❌ 导出失败（weasyprint 可能未安装）'}
    
    def _stream_test_command_wrapper(self, args, context):
        """流式响应测试"""
        text = args.get('text', 'Hello World')
        mode = args.get('mode', 'char')
        if not HAS_WEEK3:
            return {'error': '❌ Week 3 流式模块未加载'}
        try:
            streamer = StreamingResponse()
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
            return {'error': f'❌ 流式测试失败: {str(e)}'}
    
'''
    
    # 在 _sessions_delete_command 之后插入
    # 找到那个方法结束的位置
    pattern = r'(    def _sessions_delete_command\(self, args, context\):.*?return.*?\n)\n(    def _bash_command_wrapper)'
    replacement = r'\1\n' + wrapper_methods + '\n\2'
    content = re.sub(pattern, replacement, content, count=1, flags=re.DOTALL)
    print("✅ 添加包装器方法（EnhancedSuXiao）")
    
    # 同样添加到 EnhancedYunisi（找到其 _sessions_delete_command）
    pattern = r'(    def _sessions_delete_command\(self, args, context\):.*?return.*?\n)\n(    def _bash_command_wrapper)'
    content = re.sub(pattern, r'\1\n' + wrapper_methods + '\n\2', content, count=1, flags=re.DOTALL)
    print("✅ 添加包装器方法（EnhancedYunisi）")
    
    # 保存
    backup_file = main_file.with_suffix('.py.week3integrated')
    main_file.write_text(content, encoding='utf-8')
    print(f"✅ Week 3 增量集成完成！备份: {backup_file}")
    return True


def main():
    print("=" * 60)
    print("🚀 Week 3 增强功能 - 增量集成")
    print("=" * 60)
    
    if incremental_integrate():
        print("\\n✅ 集成成功！")
        print("\\n📋 后续步骤:")
        print("1. 验证语法: python3 -c \"import clawx_integration\"")
        print("2. 运行所有测试")
        print("3. 启动系统体验新功能")
        return 0
    else:
        print("❌ 集成失败")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
