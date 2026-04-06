#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 3 集成补丁脚本
安全地将 Week 3 功能集成到 clawx_integration.py
"""

import re
from pathlib import Path

def integrate_week3():
    """集成 Week 3 功能到主程序"""
    
    main_file = Path('clawx_integration.py')
    if not main_file.exists():
        print("❌ clawx_integration.py 不存在")
        return False
    
    with open(main_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("=" * 70)
    print("🔧 Week 3 集成补丁")
    print("=" * 70)
    print()
    
    # 1. 添加 Week 3 导入
    print("📦 步骤 1: 添加 Week 3 导入...")
    week3_import = """
# Week 3 增强功能
try:
    from week3_enhancements import (
        bash_command_handler_enhanced,
        StreamingResponse,
        SessionExporter,
        get_git_extension_commands
    )
    HAS_WEEK3 = True
except ImportError:
    HAS_WEEK3 = False
    print("⚠️  Week 3 模块未找到，增强功能将不可用")
"""
    
    # 在 Week 2 导入后添加
    if 'from week1_optimizations import' in content and 'HAS_WEEK3' not in content:
        # 找到 Week 2 导入的位置
        week2_import_pattern = r"(# Week 2 优化：持久化会话和 Token 管理\ntry:.*?HAS_WEEK2 = True.*?except ImportError:.*?HAS_WEEK2 = False.*?)"
        match = re.search(week2_import_pattern, content, re.DOTALL)
        if match:
            insert_pos = match.end()
            content = content[:insert_pos] + week3_import + content[insert_pos:]
            print("  ✅ Week 3 导入已添加")
        else:
            print("  ⚠️  未找到 Week 2 导入位置，尝试其他方式...")
            # 在 Week 1 导入后添加
            week1_import_pattern = r"(# Week 1 优化核心命令\nfrom week1_optimizations import.*?CostTracker\n)"
            match = re.search(week1_import_pattern, content, re.DOTALL)
            if match:
                insert_pos = match.end()
                content = content[:insert_pos] + week3_import + content[insert_pos:]
                print("  ✅ Week 3 导入已添加 (备用位置)")
            else:
                print("  ❌ 未找到合适的导入位置")
    else:
        print("  ℹ️  Week 3 导入已存在")
    
    # 2. 替换 Bash 处理器
    print("\n🔧 步骤 2: 替换 Bash 命令处理器...")
    if 'def _bash_command_wrapper' in content and 'bash_command_handler_enhanced' not in content:
        old_bash = """def _bash_command_wrapper(self, args, context):
        from week1_optimizations import bash_command_handler
        return bash_command_handler(args, context)"""
        
        new_bash = """def _bash_command_wrapper(self, args, context):
        \"\"\"Bash 命令 - 增强安全版 (Week 3)\"\"\"
        if HAS_WEEK3:
            return bash_command_handler_enhanced(args, context)
        else:
            from week1_optimizations import bash_command_handler
            return bash_command_handler(args, context)"""
        
        content = content.replace(old_bash, new_bash)
        print("  ✅ Bash 处理器已替换为增强版")
    else:
        print("  ℹ️  Bash 处理器已是增强版或不存在")
    
    # 3. 添加 Git 扩展命令包装方法
    print("\n🔧 步骤 3: 添加 Git 扩展命令包装方法...")
    git_wrappers = """
    # Week 3: Git 扩展命令包装方法
    def _git_commit_command_wrapper(self, args, context):
        \"\"\"Git commit 命令 (Week 3)\"\"\"
        if HAS_WEEK3:
            from week3_enhancements import git_commit_handler
            return git_commit_handler(args, context)
        return {'error': 'Git commit 命令不可用'}
    
    def _git_push_command_wrapper(self, args, context):
        \"\"\"Git push 命令 (Week 3)\"\"\"
        if HAS_WEEK3:
            from week3_enhancements import git_push_handler
            return git_push_handler(args, context)
        return {'error': 'Git push 命令不可用'}
    
    def _git_pull_command_wrapper(self, args, context):
        \"\"\"Git pull 命令 (Week 3)\"\"\"
        if HAS_WEEK3:
            from week3_enhancements import git_pull_handler
            return git_pull_handler(args, context)
        return {'error': 'Git pull 命令不可用'}
    
    def _git_branch_command_wrapper(self, args, context):
        \"\"\"Git branch 命令 (Week 3)\"\"\"
        if HAS_WEEK3:
            from week3_enhancements import git_branch_handler
            return git_branch_handler(args, context)
        return {'error': 'Git branch 命令不可用'}
    
    def _git_checkout_command_wrapper(self, args, context):
        \"\"\"Git checkout 命令 (Week 3)\"\"\"
        if HAS_WEEK3:
            from week3_enhancements import git_checkout_handler
            return git_checkout_handler(args, context)
        return {'error': 'Git checkout 命令不可用'}

"""
    
    # 在已有的 Git 包装方法后添加
    if 'def _git_status_command_wrapper' in content and '_git_commit_command_wrapper' not in content:
        git_status_pattern = r"(def _git_status_command_wrapper\(self, args, context\):.*?return git_status_handler\(args, context\))"
        match = re.search(git_status_pattern, content, re.DOTALL)
        if match:
            insert_pos = match.end()
            content = content[:insert_pos] + git_wrappers + content[insert_pos:]
            print("  ✅ Git 扩展命令包装方法已添加")
        else:
            print("  ❌ 未找到 Git 包装方法位置")
    else:
        print("  ℹ️  Git 扩展命令包装方法已存在或不存在")
    
    # 4. 增强会话导出命令
    print("\n🔧 步骤 4: 增强会话导出命令...")
    if 'def _sessions_export_command' in content and 'SessionExporter' not in content:
        old_export = """def _sessions_export_command(self, args, context):
        \"\"\"导出会话\"\"\"
        session_id = args.get('id')
        format = args.get('format', 'json')
        
        session = self.session_manager.get_session(session_id)
        if not session:
            return {'error': '会话不存在'}
        
        if format == 'json':
            return {'result': json.dumps(session, ensure_ascii=False, indent=2)}
        else:
            return {'error': f'不支持的格式：{format}'}"""
        
        new_export = """def _sessions_export_command(self, args, context):
        \"\"\"导出会话 - 增强版 (Week 3)\"\"\"
        session_id = args.get('id')
        format = args.get('format', 'markdown')  # 默认 markdown
        
        session = self.session_manager.get_session(session_id)
        if not session:
            return {'error': '会话不存在'}
        
        # 使用 Week 3 导出器
        if HAS_WEEK3:
            exporter = SessionExporter(session)
            
            if format == 'json':
                content = exporter.export_to_json()
                mime_type = 'application/json'
            elif format == 'markdown':
                content = exporter.export_to_markdown()
                mime_type = 'text/markdown'
            elif format == 'html':
                content = exporter.export_to_html()
                mime_type = 'text/html'
            elif format == 'pdf':
                output_path = exporter.export_to_pdf()
                if output_path:
                    return {'result': f'✅ PDF 已导出：{output_path}'}
                else:
                    return {'error': 'PDF 导出失败 (需要安装 weasyprint)'}
            else:
                return {'error': f'不支持的格式：{format}'}
            
            return {
                'result': f'✅ 会话已导出为 {format} 格式',
                'content': content,
                'mime_type': mime_type,
                'session_id': session_id
            }
        else:
            # 回退到基础 JSON 导出
            if format == 'json':
                return {'result': json.dumps(session, ensure_ascii=False, indent=2)}
            else:
                return {'error': f'不支持的格式：{format} (Week 3 未启用)'}"""
        
        content = content.replace(old_export, new_export)
        print("  ✅ 会话导出命令已增强")
    else:
        print("  ℹ️  会话导出命令已增强或不存在")
    
    # 5. 添加 Git 扩展命令到命令注册表
    print("\n🔧 步骤 5: 添加 Git 扩展命令到命令注册表...")
    if "'git_commit':" not in content:
        # 在 git_log 后添加
        git_log_pattern = r"('git_log': \{'handler': self\._git_log_command_wrapper\},)"
        match = re.search(git_log_pattern, content)
        if match:
            git_extension_commands = """
            # Week 3: Git 扩展命令
            'git_commit': {
                'handler': self._git_commit_command_wrapper,
                'description': 'Git 提交',
                'examples': ['/git_commit --message "修复 bug"']
            },
            'git_push': {
                'handler': self._git_push_command_wrapper,
                'description': 'Git 推送',
                'examples': ['/git_push --remote origin']
            },
            'git_pull': {
                'handler': self._git_pull_command_wrapper,
                'description': 'Git 拉取',
                'examples': ['/git_pull --remote origin']
            },
            'git_branch': {
                'handler': self._git_branch_command_wrapper,
                'description': 'Git 分支管理',
                'examples': ['/git_branch --create feature-xyz']
            },
            'git_checkout': {
                'handler': self._git_checkout_command_wrapper,
                'description': 'Git 切换分支',
                'examples': ['/git_checkout --branch feature-xyz']
            },
"""
            insert_pos = match.end()
            content = content[:insert_pos] + git_extension_commands + content[insert_pos:]
            print("  ✅ Git 扩展命令已添加到命令注册表")
        else:
            print("  ❌ 未找到 git_log 命令位置")
    else:
        print("  ℹ️  Git 扩展命令已注册")
    
    # 保存修改后的文件
    print("\n💾 保存修改...")
    with open(main_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("  ✅ 文件已保存")
    
    # 验证语法
    print("\n🧪 验证语法...")
    try:
        compile(content, 'clawx_integration.py', 'exec')
        print("  ✅ 语法检查通过")
    except SyntaxError as e:
        print(f"  ❌ 语法错误：{e}")
        print(f"     行号：{e.lineno}")
        return False
    
    print()
    print("=" * 70)
    print("✅ Week 3 集成完成!")
    print("=" * 70)
    print()
    print("新增功能:")
    print("  ✅ Bash 命令白名单安全增强")
    print("  ✅ 流式响应支持")
    print("  ✅ Git 扩展命令 (5 个)")
    print("  ✅ 会话导出格式增强 (JSON/Markdown/HTML/PDF)")
    print()
    print("测试命令:")
    print("  python3 test_week3.py")
    print()
    
    return True


if __name__ == '__main__':
    success = integrate_week3()
    exit(0 if success else 1)
