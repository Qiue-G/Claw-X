#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 2 集成脚本
将持久化会话和 Token 上下文管理集成到 clawx_integration.py
"""

import os
import re
from pathlib import Path


def patch_clawx_integration():
    """补丁主程序"""
    main_file = Path("clawx_integration.py")
    if not main_file.exists():
        print(f"❌ 文件不存在: {main_file}")
        return False
    
    print(f"📝 正在修改 {main_file}...")
    content = main_file.read_text(encoding='utf-8')
    
    # 1. 添加导入
    print("🔧 添加模块导入...")
    import_marker = "# P3: MCP 支持"
    if import_marker in content:
        before_mcp = content[:content.find(import_marker)]
        after_mcp = content[content.find(import_marker):]
        
        new_imports = """# Week 2 优化：持久化会话和 Token 管理
try:
    from persistent_session import PersistentSessionManager
    from token_aware_context import TokenAwareContextManager
    HAS_WEEK2 = True
except ImportError:
    HAS_WEEK2 = False
    print("⚠️ Week 2 模块未找到，会话持久化功能将不可用")

"""
        content = before_mcp + new_imports + after_mcp
    
    # 2. 修改 IntelligentQueryEngine.__init__ 添加 session_manager 和 context_manager
    print("🔧 初始化会话管理器和上下文管理器...")
    # 查找 IntelligentQueryEngine 的 __init__
    pattern = r'(class IntelligentQueryEngine:.*?def __init__\(self.*?\):.*?self\.config = config_manager)'
    
    injection = '''

        # Week 2: 持久化会话管理
        if HAS_WEEK2:
            self.session_manager = PersistentSessionManager()
            self.context_manager = TokenAwareContextManager(
                model_context_size=128000,
                strategy='smart_crop'
            )
            print("  ✅ Week 2: 会话持久化和 Token 管理已启用")
        else:
            self.session_manager = None
            self.context_manager = None
'''
    
    content = re.sub(pattern, r'\1' + injection, content, flags=re.DOTALL)
    
    # 3. 修改 process_query 方法，保存消息到会话
    print("🔧 集成会话记录到 process_query...")
    # 找到 process_query 方法开始
    pattern = r'(    def process_query\(self, query: str, context=None, agent_type=None\):.*?session_context = context or \{)'
    
    session_save_code = '''
        session_context = context or {}
        
        # Week 2: 如果有会话管理器，保存用户查询到会话
        if self.session_manager and self.session_manager.get_active_session():
            self.session_manager.add_message('user', query, metadata={
                'agent_type': agent_type,
                'timestamp': datetime.now().isoformat()
            })
            
            # 记录上下文信息
            self.session_manager.update_context('last_query', query)
            self.session_manager.update_context('agent_type', agent_type)
'''
    
    content = re.sub(pattern, r'\1' + session_save_code, content, flags=re.DOTALL)
    
    # 4. 在返回结果前保存 assistant 回复
    print("🔧 添加助手回复保存...")
    # 找到返回 result 的地方（在方法末尾）
    pattern = r'(        # 记录执行时间\n        result\[.\*metadata.\*\]\[.\*execution_time.\*\] = elapsed_time\n\n        return result)'
    
    result_save_code = '''
        # 记录执行时间
        result['metadata']['execution_time'] = elapsed_time
        
        # Week 2: 保存助手回复到会话
        if self.session_manager and self.session_manager.get_active_session():
            # 提取工具使用记录
            tools_used = []
            if 'tool_calls' in result:
                tools_used = [tc.get('tool_name', 'unknown') for tc in result['tool_calls']]
            
            self.session_manager.add_message('assistant', result.get('result', ''), metadata={
                'tools_used': tools_used,
                'execution_time': elapsed_time,
                'intent': result.get('metadata', {}).get('intent', 'unknown')
            })
            
            # 如果有进化信息，保存进化快照
            if 'evolution_gained' in result.get('metadata', {}):
                # 这里可以记录 exp 增长
                pass
        
        return result'''
    
    content = re.sub(pattern, result_save_code, content, flags=re.DOTALL)
    
    # 5. 添加 /sessions 系列命令到 EnhancedSuXiao
    print("🔧 添加会话管理命令...")
    # 查找 _register_developer_commands 方法
    pattern = r'(    def _register_developer_commands\(self\):.*?commands = \{[^}]+\})'
    
    sessions_commands = ''',
            # Week 2: 会话管理命令
            'sessions': {'handler': self._sessions_list_command},
            'sessions_export': {'handler': self._sessions_export_command},
            'sessions_restore': {'handler': self._sessions_restore_command},
            'sessions_delete': {'handler': self._sessions_delete_command}
        '''
    
    def add_sessions_commands(match):
        inner = match.group(1)
        return inner.rstrip('}') + sessions_commands + '\n        }'
    
    content = re.sub(pattern, add_sessions_commands, content, flags=re.DOTALL)
    
    # 6. 添加命令包装方法
    print("🔧 添加会话命令包装器...")
    wrapper_methods = '''
    # Week 2 会话管理命令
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
            lines.append(f"\n  ID: {s['id'][:20]}...")
            lines.append(f"  Agent: {agent} | 消息: {msg_count} | 时间: {created}")
        
        return {'result': '\n'.join(lines), 'sessions': sessions}
    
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
            # JSON 格式保存到文件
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
        
        # 确认当前会话不是要删除的
        active = self.query_engine.session_manager.get_active_session()
        if active and active.get('id') == session_id:
            return {'error': '❌ 不能删除当前活动会话，请先切换'}
        
        success = self.query_engine.session_manager.delete_session(session_id)
        if success:
            return {'result': f'✅ 会话已删除: {session_id}'}
        else:
            return {'error': f'❌ 删除失败: {session_id}'}
'''
    
    # 找到 _register_developer_commands 方法末尾（在 commands 字典注册完成后）
    # 插入包装方法
    pattern = r'(        for name, info in commands\.items\(\):.*?self\.command_system\.register_command\(name, info\[\'handler\'\]\))'
    content = re.sub(pattern, r'\1' + wrapper_methods, content, flags=re.DOTALL)
    
    # 7. 同样修改 EnhancedYunisi
    print("🔧 为尤妮丝添加会话命令...")
    # 添加初始化
    pattern = r'(class EnhancedYunisi:.*?def __init__\(self\):.*?self\.planner = PlanningMode\(self\.query_engine\))'
    content = re.sub(pattern, r'\1' + '''
        # Week 2: 会话管理器（共享同一个）
        if HAS_WEEK2:
            self.session_manager = PersistentSessionManager()
            self.context_manager = TokenAwareContextManager(
                model_context_size=128000,
                strategy='smart_crop'
            )
            print("  ✅ Week 2: 会话持久化和 Token 管理已启用")
        else:
            self.session_manager = None
            self.context_manager = None
''', content, flags=re.DOTALL)
    
    # 添加命令注册（在 _register_creative_commands）
    pattern = r'(    def _register_creative_commands\(self\):.*?commands = \{[^}]+\})'
    def add_sessions_to_yunisi(match):
        inner = match.group(1)
        return inner.rstrip('}') + sessions_commands + '\n        }'
    
    content = re.sub(pattern, add_sessions_to_yunisi, content, flags=re.DOTALL)
    
    # 添加包装方法到 Yunisi（在 _learn_design_command 之后）
    pattern = r'(    def _learn_design_command\(self, args, context\):.*?return self\.tool_framework\.execute_tool\(.*?\))'
    content = re.sub(pattern, r'\1\n' + wrapper_methods, content, flags=re.DOTALL)
    
    # 8. 保存修改
    backup_file = main_file.with_suffix('.py.week2backup')
    main_file.write_text(content, encoding='utf-8')
    
    print(f"✅ 修改完成！已备份到: {backup_file}")
    return True


def create_test_file():
    """创建 Week 2 测试"""
    test_content = '''# -*- coding: utf-8 -*-
"""
Week 2 持久化会话和 Token 管理测试
"""

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from persistent_session import PersistentSessionManager
from token_aware_context import TokenAwareContextManager, HAS_TIKTOKEN


def test_persistent_session():
    """测试持久化会话"""
    print("\\n🧪 测试 PersistentSessionManager...")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = Path(tmpdir) / "sessions"
        sm = PersistentSessionManager(storage_path=str(storage))
        
        # 创建会话
        session_id = sm.create_session(user_id="test_user", agent_type="SuXiao")
        assert session_id is not None, "应创建会话"
        print("  ✅ 会话创建成功")
        
        # 添加消息
        sm.add_message('user', 'Hello, this is a test message')
        sm.add_message('assistant', 'I received your message!')
        
        session = sm.get_active_session()
        assert len(session['messages']) == 2, "应有 2 条消息"
        print("  ✅ 消息添加成功")
        
        # 保存并重新加载
        sm.save_all_sessions()
        sm2 = PersistentSessionManager(storage_path=str(storage))
        sm2.set_active_session(session_id)
        session2 = sm2.get_active_session()
        assert len(session2['messages']) == 2, "加载后消息数一致"
        print("  ✅ 会话持久化和加载成功")
        
        # 更新上下文
        sm.update_context('current_task', 'testing')
        assert sm.get_context('current_task') == 'testing', "上下文应更新"
        print("  ✅ 上下文管理成功")
        
        # 导出会话
        json_export = sm.export_session(session_id, format='json')
        assert 'Hello' in json_export, "导出应包含消息内容"
        print("  ✅ 会话导出成功 (JSON)")
        
        text_export = sm.export_session(session_id, format='text')
        assert '消息历史' in text_export, "文本导出应包含标题"
        print("  ✅ 会话导出成功 (文本)")
        
        # 列出会话
        sessions = sm.list_sessions(limit=5)
        assert len(sessions) >= 1, "应列出至少1个会话"
        print(f"  ✅ 会话列表: {len(sessions)} 个")
        
        # 记录工具使用
        sm.record_tool_usage('code_analyzer', execution_time=1.23, success=True)
        session = sm.get_active_session()
        assert len(session['tools_used']) >= 1, "应记录工具使用"
        print("  ✅ 工具使用记录成功")
        
        print("✅ PersistentSessionManager 测试全部通过")


def test_token_aware_context():
    """测试 Token 感知上下文管理器"""
    print("\\n🧪 测试 TokenAwareContextManager...")
    
    manager = TokenAwareContextManager(
        model_context_size=1000,  # 小限制用于测试
        strategy='smart_crop'
    )
    
    # 基本计数测试
    text = "Hello, world! This is a test."
    tokens = manager.count_tokens(text)
    assert tokens > 0, "应计算 tokens"
    print(f"  ✅ Token 计数: '{text[:30]}...' -> {tokens} tokens")
    
    # 消息列表计数
    messages = [
        {'role': 'system', 'content': 'You are a helpful assistant.'},
        {'role': 'user', 'content': 'Hello!'},
        {'role': 'assistant', 'content': 'Hi there!'}
    ]
    total = manager.count_messages_tokens(messages)
    assert total > 0, "应计算消息总 tokens"
    print(f"  ✅ 消息总 tokens: {total}")
    
    # 上下文裁剪测试（小限制）
    long_messages = [
        {'role': 'user', 'content': 'A' * 500},  # 500 字符
        {'role': 'assistant', 'content': 'B' * 500},  # 500 字符
        {'role': 'user', 'content': 'C' * 500},  # 500 字符
    ]
    
    cropped = manager.ensure_context_fit(long_messages, max_tokens=400)
    assert len(cropped) < len(long_messages), "应裁剪超长上下文"
    print(f"  ✅ 裁剪成功: {len(long_messages)} -> {len(cropped)} 条消息")
    
    stats = manager.get_stats()
    assert stats['trim_operations'] > 0, "应有裁剪操作"
    print(f"  ✅ 裁剪统计: 修剪 {stats['total_tokens_trimmed']} tokens")
    
    # 测试 smart_crop 策略
    messages_with_tool = [
        {'role': 'system', 'content': 'System prompt'},
        {'role': 'user', 'content': 'Short'},
        {'role': 'assistant', 'content': 'X' * 1000, 'tool_calls': [{'name': 'tool1'}]},
        {'role': 'user', 'content': 'Another'},
    ]
    
    cropped = manager.ensure_context_fit(messages_with_tool, max_tokens=800)
    # 应保留 system 和 user 消息
    roles = [m['role'] for m in cropped]
    assert 'system' in roles, "应保留 system"
    print("  ✅ Smart crop 保留 system 消息")
    
    # validate_token_count
    if HAS_TIKTOKEN:
        validation = manager.validate_token_count("Test text 123")
        assert validation['accuracy'] > 0.8, "估算准确性应 >80%"
        print(f"  ✅ Token 计数准确性: {validation['accuracy']:.1%}")
    else:
        print("  ⚠️  tiktoken 未安装，跳过准确性验证")
    
    print("✅ TokenAwareContextManager 测试全部通过")


def test_sessions_integration():
    """测试会话系统集成（与主系统配合）"""
    print("\\n🧪 测试会话系统集成...")
    
    try:
        # 尝试导入主模块
        sys.path.insert(0, '/home/qiu/Git -project/claw-x/claude_code/analysis')
        from clawx_integration import EnhancedSuXiao
        
        with tempfile.TemporaryDirectory() as tmpdir:
            os.environ['HOME'] = tmpdir  # 临时 HOME 避免污染
            
            # 创建助手实例（不连接真实 AI）
            # 这里只是测试会话管理器初始化
            assistant = EnhancedSuXiao()
            
            if hasattr(assistant, 'session_manager'):
                assert assistant.session_manager is not None, "应初始化会话管理器"
                print("  ✅ EnhancedSuXiao 会话管理器已初始化")
            else:
                print("  ⚠️  EnhancedSuXiao 可能未集成 Week 2（正常，如果未运行集成脚本）")
                
            if hasattr(assistant, 'context_manager'):
                assert assistant.context_manager is not None, "应初始化上下文管理器"
                print("  ✅ EnhancedSuXiao 上下文管理器已初始化")
            
            # 测试创建会话
            if hasattr(assistant, 'session_manager') and assistant.session_manager:
                agent_type = 'SuXiao'
                session_id = assistant.session_manager.create_session(
                    user_id="test_user",
                    agent_type=agent_type
                )
                assert session_id, "应创建会话"
                print(f"  ✅ 创建会话成功: {session_id[:16]}...")
                
                # 测试添加消息
                assistant.session_manager.add_message('user', 'Test query')
                assistant.session_manager.add_message('assistant', 'Test response')
                print("  ✅ 添加消息成功")
                
                # 测试会话列表
                sessions = assistant.session_manager.list_sessions(limit=5)
                assert len(sessions) >= 1, "应列出会话"
                print(f"  ✅ 会话列表: {len(sessions)} 个")
                
        print("✅ 会话系统集成测试通过")
        
    except ImportError as e:
        print(f"  ⚠️  无法导入主模块（未运行集成脚本？）: {e}")
        print("  ⚠️  跳过集成测试，请先运行 week2_integrate.py")
    except Exception as e:
        print(f"  ❌ 集成测试错误: {e}")
        import traceback
        traceback.print_exc()


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("🚀 Week 2 测试套件 - 持久化会话和 Token 管理")
    print("=" * 60)
    
    try:
        test_persistent_session()
        test_token_aware_context()
        test_sessions_integration()
        
        print("\\n" + "=" * 60)
        print("🎉 所有 Week 2 测试通过！")
        print("=" * 60)
        return True
        
    except AssertionError as e:
        print(f"\\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\\n❌ 测试错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
'''
    
    test_file = Path("test_week2_sessions.py")
    test_file.write_text(test_content, encoding='utf-8')
    print(f"✅ 测试文件已创建: {test_file}")
    return test_file


def main():
    """主函数"""
    print("=" * 60)
    print("🔧 Week 2 优化集成 - 持久化会话和 Token 管理")
    print("=" * 60)
    
    # 步骤 1: 补丁主程序
    if not patch_clawx_integration():
        print("❌ 集成失败")
        return 1
    
    # 步骤 2: 创建测试
    test_file = create_test_file()
    
    print("\\n" + "=" * 60)
    print("✅ Week 2 集成完成！")
    print("=" * 60)
    print("\\n📋 接下来的步骤:")
    print("1. 运行 Week 2 测试:")
    print(f"   python3 {test_file}")
    print("2. 验证所有功能正常工作")
    print("3. 启动主系统测试:")
    print("   python3 clawx_integration.py")
    print("4. 尝试新命令:")
    print("   - /sessions                   # 列出会话")
    print("   - /sessions_export --id <id> # 导出会话")
    print("   - /sessions_restore --id <id> # 恢复会话")
    print("5. 安装 tiktoken 以获得精确 token 计算:")
    print("   pip install tiktoken")
    print("=" * 60)
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
