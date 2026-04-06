#!/usr/bin/env python3
"""
ClawX Orchestrator Pipeline 演示

展示 5 个 AI 助手（苏晓 + Explore/Plan/Verify）协作处理复杂任务。

运行：
    python3 demo_orchestrator_pipeline.py
"""

import sys
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault('USER', 'demo')

def main():
    print("=" * 60)
    print("ClawX Orchestrator Pipeline 演示")
    print("=" * 60)

    from clawx_integration import EnhancedSuXiao

    agent = EnhancedSuXiao()

    query = "从头实现一个本地文件同步工具，支持增量同步、冲突检测、可配置忽略文件"

    print(f"\n👤 用户输入：\n{query}\n")
    print("-" * 60)

    try:
        result = agent.process_query(query)
    except Exception as e:
        print(f"❌ 执行异常：{e}")
        import traceback
        traceback.print_exc()
        return

    print("\n📋 最终回复：")
    print(result)

    print("\n" + "=" * 60)
    print("演示完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
