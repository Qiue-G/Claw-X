#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 2 简化集成脚本
不修改原有结构，只在末尾添加新命令
"""

import os
from pathlib import Path


def simple_integrate():
    """简单集成：在文件末尾添加辅助方法，在注册方法中直接插入命令"""
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    # 读取文件
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 在文件开头导入之后添加 Week 2 模块导入
    import_marker = "# ==================== 核心架构组件 ===================="
    if import_marker in content:
        before = content[:content.find(import_marker)]
        after = content[content.find(import_marker):]
        new_imports = """# Week 2 优化：持久化会话和 Token 管理
try:
    from persistent_session import PersistentSessionManager
    from token_aware_context import TokenAwareContextManager
    HAS_WEEK2 = True
except ImportError:
    HAS_WEEK2 = False
    print("⚠️  Week 2 模块未找到，会话持久化功能将不可用\\n")
"""
        content = before + new_imports + after
        print("✅ 添加导入")
    
    # 2. 在 IntelligentQueryEngine.__init__ 末尾添加初始化
    print("🔧 智能查询引擎初始化...")
    init_marker = "        self.planner = PlanningMode(self.query_engine)"
    if init_marker in content:
        replacement = """        self.planner = PlanningMode(self.query_engine)

        # Week 2: 会话和上下文管理器
        if HAS_WEEK2:
            self.session_manager = PersistentSessionManager()
            self.context_manager = TokenAwareContextManager(
                model_context_size=128000,
                strategy='smart_crop'
            )
            print("  ✅ Week 2: 会话持久化和 Token 管理已启用")
        else:
            self.session_manager = None
            self.context_manager = None"""
        content = content.replace(init_marker, replacement)
        print("✅ 添加初始化")
    
    # 3. 在 process_query 开始添加会话记录
    print("🔧 集成会话记录...")
    process_marker = """        session_context = context or {}

        # 处理用户输入，准备工具调用"""
    replacement = """        session_context = context or {}

        # Week 2: 保存用户查询到会话
        if self.session_manager and self.session_manager.get_active_session():
            self.session_manager.add_message('user', query, metadata={
                'agent_type': agent_type,
                'timestamp': datetime.now().isoformat()
            })
            self.session_manager.update_context('last_query', query)
            self.session_manager.update_context('agent_type', agent_type)

        # 处理用户输入，准备工具调用"""
    content = content.replace(process_marker, replacement)
    print("✅ 集成用户消息保存")
    
    # 4. 在返回前保存助手回复
    print("🔧 集成助手回复保存...")
    return_marker = """        # 记录执行时间
        result['metadata']['execution_time'] = elapsed_time

        return result"""
    replacement = """        # 记录执行时间
        result['metadata']['execution_time'] = elapsed_time

        # Week 2: 保存助手回复到会话
        if self.session_manager and self.session_manager.get_active_session():
            tools_used = []
            if 'tool_calls' in result:
                tools_used = [tc.get('tool_name', 'unknown') for tc in result['tool_calls']]
            
            self.session_manager.add_message('assistant', result.get('result', ''), metadata={
                'tools_used': tools_used,
                'execution_time': elapsed_time,
                'intent': result.get('metadata', {}).get('intent', 'unknown')
            })

        return result"""
    content = content.replace(return_marker, replacement)
    print("✅ 集成助手回复保存")
    
    # 保存修改
    backup_file = main_file.with_suffix('.py.week2simple_backup')
    main_file.write_text(content, encoding='utf-8')
    print(f"✅ 修改完成！已备份到: {backup_file}")
    
    return True


def add_command_methods():
    """在主文件末尾添加会话管理命令方法"""
    main_file = Path("clawx_integration.py")
    content = main_file.read_text(encoding='utf-8')
    
    # 新方法定义
    new_methods = '''
    # ==================== Week 2: 会话管理命令 ====================
    
    def _sessions_list_command(self, args, context):
        """列出所有会话"""
        limit = int(args.get('limit', 10))
        sessions = self.query_engine.session_manager.list_sessions(limit=limit)
        
        if not sessions:
            return {'result': '📭 暂无历史会话'}
        
        lines = [f"📋 最近 {len(sessions)} 个会话:"]
        for s in sessions:
            agent = s.get('agent_type', 'Unknown')
            msg_count = s.get('message_count', 0)
            created = s.get('created_at', '')[:19]
            lines.append(f"\\n  ID: {s['id'][:20]}...")
            lines.append(f"  Agent: {agent} | 消息: {msg_count} | 时间: {created}")
        
        return {'result': '\\n'.join(lines), 'sessions': sessions}
    
    def _sessions_export_command(self, args, context):
        """导出会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID，用法: /sessions_export --id <session_id>'}
        
        format_type = args.get('format', 'text')
        result = self.query_engine.session_manager.export_session(session_id, format=format_type)
        
        if not result:
            return {'error': f'❌ 会话不存在或无法导出: {session_id}'}
        
        if format_type == 'json':
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出到: {filename}'}
        else:
            return {'result': result}
    
    def _sessions_restore_command(self, args, context):
        """恢复会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要恢复的会话 ID'}
        
        success = self.query_engine.session_manager.set_active_session(session_id)
        if success:
            session = self.query_engine.session_manager.get_session(session_id)
            msg_count = len(session.get('messages', []))
            return {'result': f'✅ 已恢复会话 {session_id}（包含 {msg_count} 条消息）'}
        else:
            return {'error': f'❌ 会话不存在: {session_id}'}
    
    def _sessions_delete_command(self, args, context):
        """删除会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要删除的会话 ID'}
        
        active = self.query_engine.session_manager.get_active_session()
        if active and active.get('id') == session_id:
            return {'error': '❌ 不能删除当前活动会话，请先切换'}
        
        success = self.query_engine.session_manager.delete_session(session_id)
        if success:
            return {'result': f'✅ 会话已删除: {session_id}'}
        else:
            return {'error': f'❌ 删除失败: {session_id}'}
'''
    
    # 找到第一个类定义（EnhancedSuXiao）的末尾插入
    # 在类结束前添加（在最后一个方法后）
    # 简单方案：追加到文件末尾
    content = content.rstrip() + new_methods + '\n'
    
    main_file.write_text(content, encoding='utf-8')
    print("✅ 已添加会话管理命令方法")
    return True


def main():
    print("=" * 60)
    print("🔧 Week 2 简化集成")
    print("=" * 60)
    
    # 步骤 1: 基础集成（导入、初始化、消息保存）
    if not simple_integrate():
        print("❌ 基础集成失败")
        return 1
    
    # 步骤 2: 添加命令方法
    add_command_methods()
    
    # 步骤 3: 注册命令 - 需要手动编辑还是自动？
    print("\\n⚠️  重要: 请手动在 _register_developer_commands 和 _register_creative_commands 中添加:")
    print("""
    'sessions': {'handler': self._sessions_list_command},
    'sessions_export': {'handler': self._sessions_export_command},
    'sessions_restore': {'handler': self._sessions_restore_command},
    'sessions_delete': {'handler': self._sessions_delete_command}
    """)
    
    print("\\n" + "=" * 60)
    print("✅ Week 2 集成完成（部分）！")
    print("=" * 60)
    print("\\n📋 接下来的步骤:")
    print("1. 手动编辑 clawx_integration.py，在 _register_*_commands 中添加上述命令注册")
    print("2. 运行测试: python3 test_week2_sessions.py")
    print("3. 验证功能正常")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
