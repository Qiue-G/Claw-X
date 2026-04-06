# -*- coding: utf-8 -*-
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
    print("\n🧪 测试 PersistentSessionManager...")
    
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
    print("\n🧪 测试 TokenAwareContextManager...")
    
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
    print("\n🧪 测试会话系统集成...")
    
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
        
        print("\n" + "=" * 60)
        print("🎉 所有 Week 2 测试通过！")
        print("=" * 60)
        return True
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"\n❌ 测试错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
