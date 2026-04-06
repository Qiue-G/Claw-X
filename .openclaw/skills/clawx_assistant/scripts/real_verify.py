# -*- coding: utf-8 -*-
"""
真实验证脚本 - 模拟 OpenClaw 加载技能的过程

运行方式:
    cd /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant
    python3 real_verify.py
"""

import sys
import os

# 添加当前目录到 sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

print("="*60)
print("🔍 真实验证：模拟 OpenClaw 加载技能")
print("="*60)
print("\n步骤 1: 清理 Python 缓存...")
import subprocess
result = subprocess.run(
    ['find', BASE_DIR, '-name', '*.pyc', '-delete'],
    capture_output=True,
    text=True
)
result = subprocess.run(
    ['find', BASE_DIR, '-type', 'd', '-name', '__pycache__', '-exec', 'rm', '-rf', '{}', '+'],
    capture_output=True,
    text=True
)
print("  ✅ 缓存清理完成")

print("\n步骤 2: 导入 clawx_integration 模块...")
print("  (这会自动触发 _apply_all_patches())")
print("-"*60)

try:
    # 关键：这会触发模块级代码执行，包括 _apply_all_patches()
    import clawx_integration
    print("-"*60)
    print("  ✅ 模块导入成功")
except Exception as e:
    print(f"  ❌ 模块导入失败：{e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n步骤 3: 验证类已定义...")
if hasattr(clawx_integration, 'EnhancedSuXiao'):
    print("  ✅ EnhancedSuXiao 类已定义")
else:
    print("  ❌ EnhancedSuXiao 类未定义")
    sys.exit(1)

if hasattr(clawx_integration, 'EnhancedYunisi'):
    print("  ✅ EnhancedYunisi 类已定义")
else:
    print("  ❌ EnhancedYunisi 类未定义")
    sys.exit(1)

print("\n步骤 4: 检查补丁是否已应用...")
# 检查命令系统是否有 Week 5 的命令
test_agent = clawx_integration.EnhancedSuXiao()
command_count = len(test_agent.command_system.commands)
print(f"  命令数：{command_count}")

if command_count >= 63:
    print(f"  ✅ 命令数 >= 63 (实际：{command_count})")
else:
    print(f"  ❌ 命令数不足 63 (实际：{command_count})")

print("\n" + "="*60)
print("✅ 真实验证完成！")
print("="*60)
print("\n关键验证点:")
print("1. 模块导入时应该看到 5 条 'Week X patch applied' 日志")
print(f"2. 命令数应该 >= 63 (实际：{command_count})")
print("3. 不应该有重复应用（只在导入时输出一次）")
