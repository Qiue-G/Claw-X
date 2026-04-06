# -*- coding: utf-8 -*-
"""
验证 Week 5-10 补丁加载

运行方式:
    cd /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant
    python3 verify_patches.py
"""

import sys
import os

# 添加当前目录到 sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

print("="*60)
print("🔍 开始验证 Week 5-10 补丁加载")
print("="*60)

# 测试 1: 检查 load_all_patches.py 是否存在
print("\n[测试 1] 检查 load_all_patches.py...")
if os.path.exists(os.path.join(BASE_DIR, 'load_all_patches.py')):
    print("  ✅ load_all_patches.py 存在")
else:
    print("  ❌ load_all_patches.py 不存在")
    sys.exit(1)

# 测试 2: 尝试导入 load_all_patches
print("\n[测试 2] 导入 load_all_patches...")
try:
    from load_all_patches import load_all_patches
    print("  ✅ load_all_patches 导入成功")
except ImportError as e:
    print(f"  ❌ load_all_patches 导入失败：{e}")
    sys.exit(1)

# 测试 3: 检查 clawx_integration.py 是否包含补丁调用
print("\n[测试 3] 检查 clawx_integration.py 是否包含补丁调用...")
with open(os.path.join(BASE_DIR, 'clawx_integration.py'), 'r', encoding='utf-8') as f:
    content = f.read()
    if 'load_all_patches' in content:
        print("  ✅ clawx_integration.py 包含 load_all_patches 调用")
    else:
        print("  ❌ clawx_integration.py 不包含 load_all_patches 调用")
        sys.exit(1)

# 测试 4: 检查所有 Week 目录
print("\n[测试 4] 检查所有 Week 目录...")
required_dirs = [
    'week5_enhancements',
    'week6_enhancements',
    'week7_enhancements',
    'week9_enhancements',
    'week10_enhancements'
]
for dir_name in required_dirs:
    dir_path = os.path.join(BASE_DIR, dir_name)
    if os.path.isdir(dir_path):
        print(f"  ✅ {dir_name}/ 存在")
    else:
        print(f"  ❌ {dir_name}/ 不存在")
        sys.exit(1)

# 测试 5: 检查所有 Week 补丁文件
print("\n[测试 5] 检查所有 Week 补丁文件...")
required_files = [
    ('week5_enhancements/week5_patch.py', 'apply_week5_patch'),
    ('week6_enhancements/week6_patch.py', 'apply_week6_patch'),
    ('week7_enhancements/week7_patch.py', 'apply_week7_patch'),
    ('week9_enhancements/week9_patch.py', 'apply_week9_patch'),
    ('week10_enhancements/week10_patch.py', 'apply_week10_patch'),
]
for file_path, func_name in required_files:
    full_path = os.path.join(BASE_DIR, file_path)
    if os.path.exists(full_path):
        with open(full_path, 'r', encoding='utf-8') as f:
            if func_name in f.read():
                print(f"  ✅ {file_path} 包含 {func_name}")
            else:
                print(f"  ❌ {file_path} 不包含 {func_name}")
                sys.exit(1)
    else:
        print(f"  ❌ {file_path} 不存在")
        sys.exit(1)

print("\n" + "="*60)
print("✅ 所有验证通过！")
print("="*60)
print("\n下一步:")
print("1. 在 OpenClaw 中加载 clawx_assistant 技能")
print("2. 创建 EnhancedSuXiao 实例")
print("3. 观察控制台输出，应该看到:")
print("   - Week 5 patch applied")
print("   - Week 6 patch applied")
print("   - Week 7 patch applied")
print("   - Week 9 patch applied")
print("   - Week 10 patch applied")
print("\n4. 验证 5 项检查:")
print("   A. 补丁加载日志 (上方已显示)")
print("   B. 命令数 >= 63")
print("   C. MCP 已激活")
print("   D. 记忆系统已激活")
print("   E. Orchestrator 已初始化")
