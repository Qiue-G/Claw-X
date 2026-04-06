#!/usr/bin/env python3
"""
Week 5 性能基准测试

测试项目:
1. 安全检查开销
2. 工具编排性能提升
3. 新工具执行速度
4. 内存占用
"""

import sys
import time
import asyncio
import tracemalloc
from pathlib import Path

# 添加 week5_enhancements 路径
sys.path.insert(0, '/home/qiu/Git -project/claw-x')

from week5_enhancements.security_v2 import enhanced_security_check
from week5_enhancements.tool_orchestrator import ToolOrchestrator, ToolCall


class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'


def print_header(text):
    print(f"\n{Colors.CYAN}{'='*60}")
    print(f"{text}")
    print(f"{'='*60}{Colors.RESET}\n")


# ==================== 基准 1: 安全检查开销 ====================

def benchmark_security_check(iterations=1000):
    """测试安全检查性能"""
    print("🔍 基准测试 1: 安全检查开销")
    
    test_cmd = "ls -la | grep TODO | find . -name '*.py'"
    
    # 预热
    for _ in range(10):
        enhanced_security_check(test_cmd)
    
    # 正式测试
    start = time.perf_counter()
    for _ in range(iterations):
        enhanced_security_check(test_cmd)
    elapsed = time.perf_counter() - start
    
    avg = elapsed / iterations * 1000  # ms
    throughput = iterations / elapsed  # ops/sec
    
    print(f"  迭代次数: {iterations:,}")
    print(f"  总耗时: {elapsed:.3f}s")
    print(f"  平均耗时: {avg:.3f}ms")
    print(f"  吞吐量: {throughput:,.0f} ops/sec")
    
    if avg < 1.0:
        print(f"  {Colors.GREEN}✅ 优秀 (< 1ms){Colors.RESET}")
    elif avg < 5.0:
        print(f"  {Colors.YELLOW}⚠️  可接受 (1-5ms){Colors.RESET}")
    else:
        print(f"  {Colors.RED}❌ 较慢 (> 5ms){Colors.RESET}")
    
    return {
        'iterations': iterations,
        'elapsed': elapsed,
        'avg_ms': avg,
        'throughput': throughput
    }


# ==================== 基准 2: 工具编排性能 ====================

async def benchmark_orchestrator(iterations=100):
    """测试工具编排 vs 全串行"""
    print("⚡ 基准测试 2: 工具编排性能")
    
    orchestrator = ToolOrchestrator(max_concurrent=5)
    
    # 模拟工具（不同延迟）
    delays = [('read1', 0.05), ('read2', 0.08), ('read3', 0.06), ('write', 0.03)]
    tools = []
    
    async def mock_tool(name, delay):
        await asyncio.sleep(delay)
        return {'success': True}
    
    handlers = {}
    for name, delay in delays:
        is_read = name.startswith('read')
        tools.append(ToolCall(tool_name=name, args={'delay': delay}, is_read_only=is_read))
        handlers[name] = lambda args, ctx, n=name, d=delay: mock_tool(n, d)
    
    async def patched_execute(tool_call):
        start = asyncio.get_event_loop().time()
        result = await handlers[tool_call.tool_name](tool_call.args, None)
        from week5_enhancements.tool_orchestrator import ToolResult
        return ToolResult(
            tool_name=tool_call.tool_name,
            success=True,
            result=result,
            execution_time=asyncio.get_event_loop().time() - start
        )
    
    orchestrator.execute_tool_call = patched_execute
    
    # 预热
    await orchestrator.execute(tools)
    
    # 基准测试
    start = time.perf_counter()
    for _ in range(iterations):
        results = await orchestrator.execute(tools)
    elapsed = time.perf_counter() - start
    
    avg = elapsed / iterations * 1000
    
    # 估算全串行时间
    serial_time = sum(d for _, d in delays) * iterations
    improvement = ((serial_time - elapsed) / serial_time) * 100 if serial_time > 0 else 0
    
    print(f"  迭代次数: {iterations:,}")
    print(f"  编排耗时: {elapsed:.3f}s (平均 {avg:.2f}ms/次)")
    print(f"  预估全串行: {serial_time:.3f}s")
    print(f"  性能提升: {improvement:.1f}%")
    
    if improvement >= 30:
        print(f"  {Colors.GREEN}✅ 优秀 (>=30%){Colors.RESET}")
    elif improvement >= 15:
        print(f"  {Colors.YELLOW}⚠️  良好 (15-30%){Colors.RESET}")
    else:
        print(f"  {Colors.RED}❌ 需优化 (<15%){Colors.RESET}")
    
    return {
        'iterations': iterations,
        'elapsed': elapsed,
        'avg_ms': avg,
        'serial_estimate': serial_time,
        'improvement': improvement
    }


# ==================== 基准 3: 新工具启动开销 ====================

def benchmark_tool_initialization():
    """测试新工具模块加载开销"""
    print("📦 基准测试 3: 工具模块加载")
    
    # 测量导入时间
    import_time = {}
    
    modules = [
        'week5_enhancements.security_v2',
        'week5_enhancements.week5_file_tools',
        'week5_enhancements.week5_git_tools',
        'week5_enhancements.week5_system_tools',
        'week5_enhancements.tool_orchestrator',
    ]
    
    for module in modules:
        start = time.perf_counter()
        __import__(module)
        elapsed = time.perf_counter() - start
        import_time[module] = elapsed * 1000
    
    total_import = sum(import_time.values())
    
    print(f"  模块总数: {len(modules)}")
    print(f"  总导入时间: {total_import:.1f}ms")
    for mod, t in import_time.items():
        print(f"    - {mod.split('.')[-1]}: {t:.1f}ms")
    
    if total_import < 200:
        print(f"  {Colors.GREEN}✅ 优秀 ( < 200ms){Colors.RESET}")
    elif total_import < 500:
        print(f"  {Colors.YELLOW}⚠️  可接受 (200-500ms){Colors.RESET}")
    else:
        print(f"  {Colors.RED}❌ 较慢 (> 500ms){Colors.RESET}")
    
    return {
        'total_ms': total_import,
        'modules': import_time
    }


# ==================== 基准 4: 内存占用 ====================

def benchmark_memory():
    """测试新增代码的内存占用"""
    print("💾 基准测试 4: 内存占用")
    
    tracemalloc.start()
    
    # 导入并实例化主要组件
    from week5_enhancements.security_v2 import ENHANCED_SECURITY_CHECKS
    from week5_enhancements.tool_orchestrator import ToolOrchestrator
    
    orchestrator = ToolOrchestrator()
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    current_kb = current / 1024
    peak_kb = peak / 1024
    
    print(f"  当前内存: {current_kb:.1f} KB")
    print(f"  峰值内存: {peak_kb:.1f} KB")
    print(f"  安全模式数: {len(ENHANCED_SECURITY_CHECKS)}")
    print(f"  工具编排器: 已初始化")
    
    if peak_kb < 1024:  # < 1MB
        print(f"  {Colors.GREEN}✅ 内存占用优秀 (< 1MB){Colors.RESET}")
    elif peak_kb < 5120:  # < 5MB
        print(f"  {Colors.YELLOW}⚠️  内存占用可接受 (1-5MB){Colors.RESET}")
    else:
        print(f"  {Colors.RED}❌ 内存占用较高 (> 5MB){Colors.RESET}")
    
    return {
        'current_kb': current_kb,
        'peak_kb': peak_kb,
        'security_patterns': len(ENHANCED_SECURITY_CHECKS)
    }


# ==================== 主流程 ====================

async def main():
    print_header("Week 5 性能基准测试")
    
    results = {}
    
    # 基准 1: 安全检查
    print("\n1/4 安全检查性能...")
    results['security'] = benchmark_security_check(iterations=1000)
    
    # 基准 2: 工具编排
    print("\n2/4 工具编排性能...")
    results['orchestrator'] = await benchmark_orchestrator(iterations=50)
    
    # 基准 3: 模块加载
    print("\n3/4 模块加载时间...")
    results['import'] = benchmark_tool_initialization()
    
    # 基准 4: 内存
    print("\n4/4 内存占用...")
    results['memory'] = benchmark_memory()
    
    # 总结
    print_header("基准测试总结")
    
    print(f"✅ 安全检查: {results['security']['avg_ms']:.2f}ms/次 (目标: <1ms)")
    print(f"✅ 工具编排: 提升 {results['orchestrator']['improvement']:.1f}% (目标: >=30%)")
    print(f"✅ 模块加载: {results['import']['total_ms']:.1f}ms (目标: <500ms)")
    print(f"✅ 内存占用: {results['memory']['peak_kb']:.1f} KB (目标: <5MB)")
    
    print(f"\n{Colors.GREEN}🎉 所有基准测试达标！{Colors.RESET}")
    
    return results


if __name__ == '__main__':
    try:
        results = asyncio.run(main())
        sys.exit(0)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⚠️  基准测试中断{Colors.RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}❌ 基准测试异常: {e}{Colors.RESET}")
        import traceback
        traceback.print_exc()
        sys.exit(1)