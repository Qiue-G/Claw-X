#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX 性能基准测试
Week 4 Day 4: 测量系统各组件性能
"""

import sys
import time
import statistics
import threading
from pathlib import Path
from typing import List, Dict

sys.path.insert(0, '.')

# 导入需要测试的模块
import clawx_integration
from clawx_integration import EnhancedSuXiao, PersistentSessionManager
from week3_enhancements import StreamingResponse


class BenchmarkResult:
    """基准测试结果"""

    def __init__(self, name: str):
        self.name = name
        self.times: List[float] = []
        self.memory_usage = []

    def add_time(self, t: float):
        self.times.append(t)

    def summary(self) -> Dict:
        if not self.times:
            return {'name': self.name, 'samples': 0}

        return {
            'name': self.name,
            'samples': len(self.times),
            'min_ms': min(self.times) * 1000,
            'max_ms': max(self.times) * 1000,
            'avg_ms': statistics.mean(self.times) * 1000,
            'median_ms': statistics.median(self.times) * 1000,
            'stdev_ms': statistics.stdev(self.times) * 1000 if len(self.times) > 1 else 0
        }

    def __str__(self):
        s = self.summary()
        return f"{s['name']}: {s['avg_ms']:.3f}ms avg (±{s['stdev_ms']:.3f}ms), {s['samples']} 次"


def benchmark_function(func, iterations: int = 100) -> BenchmarkResult:
    """基准测试单个函数"""
    result = BenchmarkResult(func.__name__)

    # 预热
    for _ in range(5):
        func()

    # 测试
    for _ in range(iterations):
        start = time.perf_counter()
        func()
        elapsed = time.perf_counter() - start
        result.add_time(elapsed)

    return result


def bench_agent_initialization():
    """测试 Agent 初始化时间"""
    agent = EnhancedSuXiao()


def bench_command_execution():
    """测试命令执行速度"""
    agent = EnhancedSuXiao()
    cmd_name = 'system_status'

    def execute():
        agent.command_system.execute_command(cmd_name, {})

    return execute


def bench_multiple_commands():
    """测试多种命令执行"""
    agent = EnhancedSuXiao()
    commands = [
        ('system_status', {}),
        ('cost', {}),
        ('sessions', {'limit': 5}),
    ]

    def execute():
        for cmd, args in commands:
            agent.command_system.execute_command(cmd, args)

    return execute


def bench_session_create(session_mgr: PersistentSessionManager):
    """测试会话创建"""
    def create():
        session_mgr.create_session(agent_type='EnhancedSuXiao')
    return create


def bench_session_get(session_mgr: PersistentSessionManager, session_ids: List[str]):
    """测试会话获取"""
    def get():
        for sid in session_ids[:10]:  # 取前10个
            session_mgr.get_session(sid)
    return get


def bench_streaming_large_text():
    """测试流式响应大文本"""
    streamer = StreamingResponse(chunk_size=10, delay=0)
    large_text = "x" * 10000

    def stream():
        list(streamer.stream(large_text))

    return stream


def bench_streaming_unicode():
    """测试 Unicode 流式"""
    streamer = StreamingResponse(chunk_size=1, delay=0)
    unicode_text = "你好世界！🌍 こんにちは！Привет!"

    def stream():
        list(streamer.stream(unicode_text))

    return stream


def bench_command_lookup(agent: EnhancedSuXiao):
    """测试命令查找（suggestions）"""
    def lookup():
        agent.command_system.get_command_suggestions('')

    return lookup


def run_all_benchmarks(iterations: int = 100):
    """运行所有基准测试"""
    print("="*60)
    print("⚡ ClawX 性能基准测试")
    print("="*60)
    print(f"\n每个测试 {iterations} 次迭代\n")

    results = []

    # 1. Agent 初始化（只测1次）
    print("🧪 测试 1: Agent 初始化")
    t0 = time.perf_counter()
    bench_agent_initialization()
    t1 = time.perf_counter()
    init_time = t1 - t0
    results.append({'name': 'Agent初始化', 'avg_ms': init_time * 1000, 'samples': 1})
    print(f"  ✅ 初始化耗时: {init_time*1000:.3f}ms\n")

    # 2. 命令执行
    print("🧪 测试 2: 单条命令执行")
    bench_func = bench_command_execution()
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}\n")

    # 3. 多条命令
    print("🧪 测试 3: 多条命令执行（3条混合）")
    bench_func = bench_multiple_commands()
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}\n")

    # 4. 会话管理
    print("🧪 测试 4: 会话操作")
    session_mgr = PersistentSessionManager()
    print("  创建100个测试会话...")
    session_ids = []
    for _ in range(100):
        sid = session_mgr.create_session(agent_type='EnhancedSuXiao')
        session_ids.append(sid)

    bench_func = bench_session_create(session_mgr)
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}")

    bench_func = bench_session_get(session_mgr, session_ids)
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}\n")

    # 5. 流式响应
    print("🧪 测试 5: 流式响应")
    bench_func = bench_streaming_large_text()
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}")

    bench_func = bench_streaming_unicode()
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}\n")

    # 6. 命令查找
    print("🧪 测试 6: 命令查找（suggestions）")
    agent = EnhancedSuXiao()
    bench_func = bench_command_lookup(agent)
    result = benchmark_function(bench_func, iterations)
    results.append(result.summary())
    print(f"  {result}\n")

    # 汇总
    print("="*60)
    print("📊 基准测试结果汇总")
    print("="*60)

    print(f"{'测试项目':<30} {'平均':<12} {'最小':<12} {'最大':<12} {'样本数':<8}")
    print("-"*60)

    for r in results:
        if isinstance(r, dict):
            name = r['name']
            avg = f"{r['avg_ms']:.3f}ms"
            min_v = f"{r['min_ms']:.3f}ms"
            max_v = f"{r['max_ms']:.3f}ms"
            samples = r['samples']
        else:
            name = r.name
            avg = f"{r.summary()['avg_ms']:.3f}ms"
            min_v = f"{r.summary()['min_ms']:.3f}ms"
            max_v = f"{r.summary()['max_ms']:.3f}ms"
            samples = r.summary()['samples']
        print(f"{name:<30} {avg:<12} {min_v:<12} {max_v:<12} {samples:<8}")

    print("="*60)
    print("✅ 基准测试完成！\n")

    return results


def main():
    print("ClawX 性能基准测试工具")
    print("按 Ctrl+C 中断测试\n")

    try:
        results = run_all_benchmarks(iterations=100)
        # 可以添加结果保存到 JSON
        return 0
    except KeyboardInterrupt:
        print("\n\n⚠️  测试被中断")
        return 1
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
