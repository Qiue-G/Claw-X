#!/usr/bin/env python3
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
