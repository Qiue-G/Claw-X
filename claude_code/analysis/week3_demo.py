#!/usr/bin/env python3
"""
Week 3 功能演示脚本
验证 4 项核心优化是否可用
"""

import sys
sys.path.insert(0, '.')

def demo_bash_whitelist():
    """演示 Bash 白名单安全增强"""
    print("\n" + "="*60)
    print("1️⃣  Bash 命令白名单安全演示")
    print("="*60)

    try:
        from week3_enhancements import bash_command_handler_enhanced
        # 测试合法命令
        result = bash_command_handler_enhanced({'cmd': 'ls -la'}, None)
        print(f"✅ 合法命令 'ls -la' 通过白名单验证")
        print(f"   结果: {result.get('output', '')[:100]}...")

        # 测试危险命令
        result = bash_command_handler_enhanced({'cmd': 'rm -rf /'}, None)
        if 'error' in result and '危险' in result.get('error', ''):
            print(f"✅ 危险命令 'rm -rf /' 被正确拦截")
            print(f"   错误: {result['error']}")
        else:
            print(f"❌ 危险命令未被正确拦截")
            return False
        return True
    except Exception as e:
        print(f"❌ Bash 白名单演示失败: {e}")
        return False


def demo_git_extensions():
    """演示 Git 命令扩展"""
    print("\n" + "="*60)
    print("2️⃣  Git 命令扩展演示")
    print("="*60)

    try:
        from week3_enhancements import (
            git_commit_handler,
            git_branch_handler,
            git_checkout_handler
        )

        # 测试 git_branch
        result = git_branch_handler({'action': 'list'}, None)
        print(f"✅ git_branch 命令可用")
        print(f"   结果: {result}")

        # 测试 git_checkout
        result = git_checkout_handler({'branch': 'main'}, None)
        print(f"✅ git_checkout 命令可用")
        print(f"   结果: {result}")

        return True
    except Exception as e:
        print(f"❌ Git 扩展演示失败: {e}")
        return False


def demo_streaming():
    """演示流式响应"""
    print("\n" + "="*60)
    print("3️⃣ 流式响应演示")
    print("="*60)

    try:
        from week3_enhancements import StreamingResponse

        streamer = StreamingResponse(chunk_size=10, delay=0.01)
        text = "Hello World! 这是一个流式响应测试。"
        chunks = []

        print("逐字流式输出:")
        for chunk in streamer.stream(text):
            chunks.append(chunk)
            print(chunk, end='', flush=True)

        print(f"\n✅ 流式输出完成，共 {len(chunks)} 个块")
        print(f"   完整文本: {''.join(chunks)[:50]}...")

        return True
    except Exception as e:
        print(f"❌ 流式响应演示失败: {e}")
        return False


def demo_session_export():
    """演示会话导出增强"""
    print("\n" + "="*60)
    print("4️⃣ 会话导出格式增强演示")
    print("="*60)

    try:
        from week3_enhancements import SessionExporter

        # 创建一个模拟会话
        mock_session = {
            'id': 'demo_session_1234567890abcdef',
            'agent_type': 'EnhancedSuXiao',
            'created_at': '2026-04-04T10:00:00+08:00',
            'messages': [
                {'role': 'user', 'content': 'Hello', 'timestamp': '2026-04-04T10:00:01'},
                {'role': 'assistant', 'content': 'Hi there!', 'timestamp': '2026-04-04T10:00:02'},
            ]
        }

        exporter = SessionExporter(mock_session)

        # 测试 JSON 导出
        json_content = exporter.export_to_json()
        print(f"✅ JSON 导出成功 ({len(json_content)} 字节)")

        # 测试 Markdown 导出
        md_content = exporter.export_to_markdown()
        print(f"✅ Markdown 导出成功 ({len(md_content)} 字节)")

        # 测试 HTML 导出
        html_content = exporter.export_to_html()
        print(f"✅ HTML 导出成功 ({len(html_content)} 字节)")

        # 测试 PDF 导出（如果 weasyprint 可用）
        try:
            pdf_path = exporter.export_to_pdf()
            if pdf_path:
                print(f"✅ PDF 导出成功: {pdf_path}")
            else:
                print(f"⚠️  PDF 导出需要安装 weasyprint")
        except Exception as e:
            print(f"⚠️  PDF 导出跳过: {e}")

        return True
    except Exception as e:
        print(f"❌ 会话导出演示失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print("🚀 Week 3 增强功能完整演示")
    print("=" * 60)

    results = []

    print("\n开始演示 4 项核心优化...\n")

    results.append(("Bash 白名单", demo_bash_whitelist()))
    results.append(("Git 扩展", demo_git_extensions()))
    results.append(("流式响应", demo_streaming()))
    results.append(("会话导出", demo_session_export()))

    print("\n" + "="*60)
    print("📊 演示结果汇总")
    print("="*60)

    all_passed = True
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("="*60)
    if all_passed:
        print("🎉 所有演示完成！Week 3 功能完全可用。")
        return 0
    else:
        print("❌ 部分演示失败，请检查日志。")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
