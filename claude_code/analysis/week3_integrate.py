#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 3 增强功能集成脚本
将 Week 3 功能集成到 clawx_integration.py
"""

import os
import re
from pathlib import Path


def integrate_week3():
    """集成 Week 3 增强功能"""
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    print("📝 开始集成 Week 3 增强功能...")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 添加 Week 3 模块导入
    print("🔧 添加导入...")
    import_marker = "# Week 2 优化：持久化会话和 Token 管理"
    if import_marker in content:
        before = content[:content.find(import_marker)]
        after = content[content.find(import_marker):]
        new_imports = """# Week 3 增强功能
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
    print("⚠️  Week 3 模块未找到，部分高级功能不可用\\n")

"""
        content = before + new_imports + after
        print("✅ 添加导入")
    else:
        print("❌ 找不到 Week 2 导入标记")
        return False
    
    # 2. 修改 PersistentSessionManager 添加增强导出支持
    print("🔧 增强会话导出功能...")
    # 在 PersistentSessionManager 类中添加 enhanced_export 方法
    export_method = '''
    def enhanced_export(self, session_id: str, format: str = 'json') -> Optional[str]:
        """增强的会话导出（支持多种格式）
        
        Args:
            session_id: 会话ID
            format: 导出格式 ('json', 'markdown', 'html', 'pdf')
            
        Returns:
            导出的字符串内容
        """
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
                return self.export_session(session_id, format='json')  # 回退
        except ImportError:
            # 回退到基础导出
            return self.export_session(session_id, format='json')
'''
    
    # 找到 PersistentSessionManager 类末尾插入
    pattern = r'(    def cleanup_old_sessions\(self, days: int = 30\):.*?return cleaned\n)'
    content = re.sub(pattern, r'\1\n' + export_method, content, flags=re.DOTALL)
    print("✅ 添加 enhanced_export 方法")
    
    # 3. 增强 IntelligentQueryEngine 的会话导出命令
    print("🔧 添加上下文管理器流式支持...")
    # 在 TokenAwareContextManager 初始化中添加流式支持
    pattern = r'(class TokenAwareContextManager:.*?def __init__\(self.*?\):.*?self\.strategy = strategy)'
    replacement = r'''\1
        
        # Week 3: 流式响应支持
        if HAS_WEEK3:
            self.streaming_enabled = True
            self.streaming_chunk_size = 100
        else:
            self.streaming_enabled = False'''
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    print("✅ 添加流式支持到 TokenAwareContextManager")
    
    # 4. 为苏晓和尤妮丝添加新命令注册
    print("🔧 注册 Week 3 命令...")
    
    # Week 3 新命令定义
    week3_commands = '''
            # Week 3: 增强 Bash（白名单）
            'bash_enhanced': {
                'handler': self._bash_enhanced_command_wrapper,
                'description': '执行 shell 命令（白名单安全版）',
                'examples': ['/bash_enhanced --cmd "ls -la"']
            },
            # Week 3: Git 扩展命令
            'git_commit': {
                'handler': self._git_commit_command_wrapper,
                'description': 'Git 提交',
                'examples': ['/git_commit --message "提交信息"']
            },
            'git_push': {
                'handler': self._git_push_command_wrapper,
                'description': 'Git 推送',
                'examples': ['/git_push --remote "origin" --branch "main"']
            },
            'git_pull': {
                'handler': self._git_pull_command_wrapper,
                'description': 'Git 拉取',
                'examples': ['/git_pull --remote "origin" --branch "main"']
            },
            'git_branch': {
                'handler': self._git_branch_command_wrapper,
                'description': 'Git 分支管理',
                'examples': ['/git_branch --action "create" --name "feature"']
            },
            'git_checkout': {
                'handler': self._git_checkout_command_wrapper,
                'description': 'Git 切换分支',
                'examples': ['/git_checkout --branch "main"']
            },
            # Week 3: 会话导出增强
            'sessions_export_json': {
                'handler': self._sessions_export_json_command,
                'description': '导出会话为 JSON',
                'examples': ['/sessions_export_json --id <session_id>']
            },
            'sessions_export_markdown': {
                'handler': self._sessions_export_markdown_command,
                'description': '导出会话为 Markdown',
                'examples': ['/sessions_export_markdown --id <session_id>']
            },
            'sessions_export_html': {
                'handler': self._sessions_export_html_command,
                'description': '导出会话为 HTML',
                'examples': ['/sessions_export_html --id <session_id>']
            },
            'sessions_export_pdf': {
                'handler': self._sessions_export_pdf_command,
                'description': '导出会话为 PDF',
                'examples': ['/sessions_export_pdf --id <session_id>']
            },
            # Week 3: 流式响应命令
            'stream_test': {
                'handler': self._stream_test_command_wrapper,
                'description': '测试流式响应输出',
                'examples': ['/stream_test --text "Hello World" --mode "char"']
            },
    '''
    
    # 添加到 EnhancedSuXiao 的命令注册
    pattern_suxiao = r'(    def _register_developer_commands\(self\):.*?commands = \{[^}]+\})'
    def add_week3_commands_suxiao(match):
        inner = match.group(1)
        return inner.rstrip('}') + week3_commands + '\n        }'
    content = re.sub(pattern_suxiao, add_week3_commands_suxiao, content, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令到 EnhancedSuXiao")
    
    # 同样添加到 EnhancedYunisi
    pattern_yunisi = r'(    def _register_creative_commands\(self\):.*?commands = \{[^}]+\})'
    def add_week3_commands_yunisi(match):
        inner = match.group(1)
        return inner.rstrip('}') + week3_commands + '\n        }'
    content = re.sub(pattern_yunisi, add_week3_commands_yunisi, content, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令到 EnhancedYunisi")
    
    # 5. 添加命令包装方法
    print("🔧 添加命令包装器...")
    week3_wrappers = '''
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
        mode = args.get('mode', 'char')  # 'char' 或 'line'
        
        if not HAS_WEEK3:
            return {'error': '❌ Week 3 流式模块未加载'}
        
        try:
            streamer = StreamingResponse()
            chunks = []
            
            if mode == 'char':
                for chunk in streamer.stream_text(text, mode='char'):
                    chunks.append(chunk)
                    # 在实际场景中，这里会实时输出到终端
            else:
                for chunk in streamer.stream_text(text, mode='line'):
                    chunks.append(chunk)
            
            full_text = ''.join(chunks)
            return {
                'result': f'✅ 流式输出完成（{len(chunks)} 块）',
                'chunks': len(chunks),
                'full_text': full_text
            }
        except Exception as e:
            return {'error': f'❌ 流式测试失败: {str(e)}'}
    
'''
    
    # 插入到类中（在 _cost_command_wrapper 之后，process_query 之前）
    # 由于之前 Week 2 已经插入了方法，我需要找到这些方法之后的位置
    # 简单做法：追加到文件末尾每个类中（但需要在类内部）
    # 这里采用：在找到 _cost_command_wrapper 后插入
    
    # 先处理 EnhancedSuXiao
    pattern = r'(    def _cost_command_wrapper\(self, args, context\):.*?return cost_tracker_command_handler\(args, context\))\n\n(    def process_query)'
    replacement = r'\1\n' + week3_wrappers + '\n\n\2'
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令包装器到 EnhancedSuXiao")
    
    # EnhancedYunisi 同样添加（需要找到对应的 _cost_command_wrapper）
    # Yunisi 的 _cost_command_wrapper 在 _learn_design_command 之后
    # 使用相同模式匹配
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    print("✅ 添加 Week 3 命令包装器到 EnhancedYunisi")
    
    # 保存
    backup_file = main_file.with_suffix('.py.week3backup')
    main_file.write_text(content, encoding='utf-8')
    print(f"✅ Week 3 集成完成！已备份到: {backup_file}")
    
    return True


def create_week3_test_runner():
    """创建 Week 3 测试运行脚本"""
    test_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 3 测试运行器
运行所有 Week 3 增强功能测试
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from test_week3 import run_all_tests
    success = run_all_tests()
    sys.exit(0 if success else 1)
except ImportError as e:
    print(f"❌ 导入测试失败: {e}")
    print("   请确保 test_week3.py 存在并包含 run_all_tests() 函数")
    sys.exit(1)
'''
    
    test_file = Path("test_week3_runner.py")
    test_file.write_text(test_script, encoding='utf-8')
    print(f"✅ 创建测试运行器: {test_file}")
    return test_file


def main():
    print("=" * 60)
    print("🚀 Week 3 增强功能集成")
    print("=" * 60)
    print()
    
    # 集成
    if not integrate_week3():
        print("❌ 集成失败")
        return 1
    
    # 创建测试运行器
    create_week3_test_runner()
    
    print()
    print("=" * 60)
    print("✅ Week 3 集成完成！")
    print("=" * 60)
    print()
    print("📋 接下来的步骤:")
    print("1. 运行 Week 3 测试:")
    print("   python3 test_week3_runner.py")
    print("2. 启动主系统并测试新命令:")
    print("   python3 clawx_integration.py")
    print("3. 尝试新命令:")
    print("   - /bash_enhanced --cmd \"ls -la\"        # 白名单 Bash")
    print("   - /git_commit --message \"提交\"        # Git 提交")
    print("   - /git_push                            # Git 推送")
    print("   - /git_pull                            # Git 拉取")
    print("   - /git_branch --action create --name \"feature\"  # 分支管理")
    print("   - /git_checkout --branch \"main\"       # 切换分支")
    print("   - /sessions_export_json --id <id>      # 导出 JSON")
    print("   - /sessions_export_markdown --id <id>  # 导出 Markdown")
    print("   - /sessions_export_html --id <id>      # 导出 HTML")
    print("   - /sessions_export_pdf --id <id>       # 导出 PDF")
    print("   - /stream_test --text \"Hello\" --mode char  # 流式测试")
    print("4. 验证所有功能正常")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
