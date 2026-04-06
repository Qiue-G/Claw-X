# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
ClawX CLI (v2.1 - Week 21: 危险命令确认通道)
The high-speed entry point that routes between Fast-path and Full-LLM mode.

Week 21 Day 2 新增:
- --yes / --confirmed 参数：自动确认危险命令，写入 context.confirmed=true
- 统一确认通道：CLI 和 Interactive 共用同一套确认机制
"""

import sys
import os
import time
import argparse

# Add current dir to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.bridge import BridgeManager, ExecutionMode


def parse_args():
    """
    解析 CLI 参数（Week 21 Day 2 新增）
    
    Returns:
        argparse.Namespace: 包含 query, yes, confirmed 等字段
    """
    parser = argparse.ArgumentParser(
        description='ClawX Assistant CLI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  clawx "git status"                    # 正常执行
  clawx "bash rm -rf /tmp/test"         # 需要确认（危险命令）
  clawx --yes "bash rm -rf /tmp/test"   # 自动确认（跳过确认）
  clawx --confirmed "bash rm -rf /tmp"  # 同上（别名）

选项:
  --yes, --confirmed   自动确认所有危险命令（跳过交互式确认）
  --version, -v       显示版本信息
  --help               显示帮助信息
        """
    )
    
    # 位置参数：query（查询/命令）
    parser.add_argument('query', nargs='*', help='要执行的查询或命令')
    
    # 可选参数：确认标志
    parser.add_argument('--yes', '-y', action='store_true',
                        dest='confirmed',
                        help='自动确认危险命令（等同于 --confirmed）')
    parser.add_argument('--confirmed', action='store_true',
                        help='自动确认危险命令（等同于 --yes）')
    
    return parser.parse_args()


def main():
    start_time = time.time()
    
    # Week 21 Day 2: 解析 CLI 参数（包含 --yes/--confirmed）
    args = parse_args()
    
    # 获取 query（合并位置参数）
    query = " ".join(args.query) if args.query else ""
    
    # 1. Initialize Bridge (L7)
    bridge = BridgeManager(ExecutionMode.ONESHOT)
    
    # 如果没有 query，显示帮助并退出
    if not query:
        print("Usage: clawx <query> [--yes | --confirmed]")
        print("Use --help for more information.")
        sys.exit(0)
    
    # 2. Fast-path Decision (L1)
    if not bridge.should_initialize_full_llm(query):
        # FAST PATH: Handle without heavy initialization
        print(f"⚡ [Fast-path] Routing: {query}")
        
        # Handle internal commands directly
        if query in ['--version', '-v']:
            print("ClawX Assistant v1.9.0-dev (Week 21: 平台化与生产化)")
        elif query in ['help', '/help']:
            print("ClawX CLI Help:\n"
                  "- chat <query>\n"
                  "- status\n"
                  "- /profiler_report\n\n"
                  "Week 21 Options:\n"
                  "- --yes, --confirmed  自动确认危险命令")
        
        duration = (time.time() - start_time) * 1000
        print(f"\n✨ Done in {duration:.2f}ms (Fast-path)")
        return

    # 3. FULL PATH: Initialize the heavy assistant (L1/L2/L5)
    print("🧠 [Full-path] Initializing LLM Orchestrator...")
    from clawx_integration import ClawXAssistant
    
    # Pass the mode to Assistant to enable Bridge logic
    assistant = ClawXAssistant(mode=bridge.mode)
    
    # Week 21 Day 2: 将 --yes/--confirmed 映射到 context.confirmed=True
    context = {}
    if args.confirmed:
        context['confirmed'] = True
        print(f"✅ [Confirmation] Dangerous command auto-confirm enabled (--yes)")
    
    # Week 21 Day 3: 使用 Bridge 统一输出格式
    response = assistant.chat(query, context=context)
    
    # Week 21 Day 3: 使用 Bridge 格式化输出
    output = bridge.format_output(response)
    print(output)
    
    # Week 21 Day 3: 使用 Bridge 计算退出码
    exit_code = bridge.get_exit_code(response)
    
    duration = (time.time() - start_time) * 1000
    print(f"\n✨ Done in {duration:.2f}ms (Full-path) [exit code: {exit_code}]")
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
