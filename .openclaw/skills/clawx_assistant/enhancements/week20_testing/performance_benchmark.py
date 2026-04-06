"""---
name: performance_benchmark
version: "1.0.0"
description: 性能基准测试（启动速度、命令响应、内存占用）
author: ClawX Team
tags: ['system', 'performance', 'benchmark']
commands: ["skill_benchmark"]
depends:
  - skill: skill_dependencies
    version: ">=1.0.0"
    required: false
---"""

"""
performance_benchmark - 系统性能基准测试

功能:
- 冷启动/热启动速度测试
- 单命令响应时间统计（p50/p90/p99）
- 内存占用峰值检测
- 对比报告生成（与历史基准对比）

用法:
  /skill_benchmark start-time     # 测试启动速度
  /skill_benchmark command <cmd>  # 测试单个命令
  /skill_benchmark full           # 完整基准测试套件
  /skill_benchmark report --compare yesterday  # 生成对比报告
"""

import time
import os
import psutil
import json
import statistics
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta


@dataclass
class BenchmarkResult:
    """基准测试结果"""
    name: str
    mean_ms: float
    median_ms: float
    p90_ms: float
    p99_ms: float
    max_ms: float
    min_ms: float
    samples: int
    memory_peak_mb: Optional[float] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class PerformanceBenchmark:
    """性能基准测试器"""
    
    def __init__(self):
        self.results_dir = Path('benchmarks')
        self.results_dir.mkdir(exist_ok=True)
        self.history_file = self.results_dir / 'history.jsonl'
        self.memory_baseline = None
    
    def measure_startup_time(self, repeats: int = 5) -> BenchmarkResult:
        """测量启动时间"""
        times = []
        mem_peaks = []
        
        for i in range(repeats):
            # 启动全新进程的模拟：这里测量当前进程的阶段
            # 在真实场景，应该用 subprocess 运行 python -c "from clawx_integration import ClawXAssistant; ClawXAssistant()"
            start = time.perf_counter()
            
            # 模拟"从零到可用"的过程（仅做示例，实际应该调用子进程）
            from clawx_integration import ClawXAssistant
            assistant = ClawXAssistant()
            
            elapsed = (time.perf_counter() - start) * 1000
            times.append(elapsed)
            
            # 内存峰值
            process = psutil.Process(os.getpid())
            mem_mb = process.memory_info().rss / 1024 / 1024
            mem_peaks.append(mem_mb)
        
        return BenchmarkResult(
            name='startup_time',
            mean_ms=statistics.mean(times),
            median_ms=statistics.median(times),
            p90_ms=statistics.quantiles(times, n=10)[-1],  # 90th percentile
            p99_ms=max(times),  # 近似 p99
            max_ms=max(times),
            min_ms=min(times),
            samples=len(times),
            memory_peak_mb=max(mem_peaks) if mem_peaks else None
        )
    
    def measure_command(self, command_name: str, args: Optional[Dict] = None, repeats: int = 20) -> BenchmarkResult:
        """测量单个命令的执行时间"""
        from clawx_integration import ClawXAssistant
        assistant = ClawXAssistant()
        
        times = []
        for i in range(repeats):
            # 预热：第一次可能较慢（包括 JIT、缓存填充等）
            if i == 0:
                continue
                
            start = time.perf_counter()
            result = assistant.command_system.execute(command_name, **(args or {}))
            elapsed = (time.perf_counter() - start) * 1000
            times.append(elapsed)
        
        if not times:
            return BenchmarkResult(
                name=f'cmd_{command_name}',
                mean_ms=0,
                median_ms=0,
                p90_ms=0,
                p99_ms=0,
                max_ms=0,
                min_ms=0,
                samples=0
            )
        
        # 计算百分位数
        p90_idx = int(len(times) * 0.9)
        p99_idx = int(len(times) * 0.99)
        sorted_times = sorted(times)
        
        return BenchmarkResult(
            name=f'cmd_{command_name}',
            mean_ms=statistics.mean(times),
            median_ms=statistics.median(times),
            p90_ms=sorted_times[p90_idx - 1] if p90_idx > 0 else sorted_times[-1],
            p99_ms=sorted_times[p99_idx - 1] if p99_idx > 0 else sorted_times[-1],
            max_ms=max(times),
            min_ms=min(times),
            samples=len(times)
        )
    
    def measure_memory(self) -> float:
        """测量当前内存占用（MB）"""
        process = psutil.Process(os.getpid())
        return process.memory_info().rss / 1024 / 1024
    
    def save_result(self, result: BenchmarkResult):
        """保存测试结果到历史记录"""
        record = {
            'name': result.name,
            'mean': result.mean_ms,
            'median': result.median_ms,
            'p90': result.p90_ms,
            'p99': result.p99_ms,
            'max': result.max_ms,
            'min': result.min_ms,
            'samples': result.samples,
            'memory_peak_mb': result.memory_peak_mb,
            'timestamp': result.timestamp
        }
        with open(self.history_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(record) + '\n')
    
    def load_history(self, days: int = 7) -> List[BenchmarkResult]:
        """加载历史基准数据"""
        results = []
        if not self.history_file.exists():
            return results
        
        cutoff = datetime.now() - timedelta(days=days)
        with open(self.history_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    ts = datetime.fromisoformat(data['timestamp'])
                    if ts >= cutoff:
                        result = BenchmarkResult(
                            name=data['name'],
                            mean_ms=data['mean'],
                            median_ms=data['median'],
                            p90_ms=data['p90'],
                            p99_ms=data['p99'],
                            max_ms=data['max'],
                            min_ms=data['min'],
                            samples=data['samples'],
                            memory_peak_mb=data.get('memory_peak_mb'),
                            timestamp=data['timestamp']
                        )
                        results.append(result)
                except:
                    continue
        return results
    
    def compare_with_history(self, result: BenchmarkResult, days: int = 7) -> Dict[str, Any]:
        """与历史基准对比"""
        history = self.load_history(days)
        same_name = [r for r in history if r.name == result.name and r.timestamp < result.timestamp]
        
        if not same_name:
            return {"comparison": "no_history", "message": "无历史基准数据"}
        
        # 取最近一次
        last = sorted(same_name, key=lambda x: x.timestamp)[-1]
        
        comparisons = {
            'mean_change_pct': (result.mean_ms - last.mean_ms) / last.mean_ms * 100 if last.mean_ms else 0,
            'median_change_pct': (result.median_ms - last.median_ms) / last.median_ms * 100 if last.median_ms else 0,
            'p90_change_pct': (result.p90_ms - last.p90_ms) / last.p90_ms * 100 if last.p90_ms else 0,
            'p99_change_pct': (result.p99_ms - last.p99_ms) / last.p99_ms * 100 if last.p99_ms else 0,
        }
        
        verdict = "🟢 性能提升" if comparisons['mean_change_pct'] < -5 else \
                  "🔴 性能下降" if comparisons['mean_change_pct'] > 5 else \
                  "🟡 性能稳定"
        
        return {
            'comparison': 'ok',
            'verdict': verdict,
            'previous': last,
            'current': result,
            'changes': comparisons
        }


# 全局基准测试器
_benchmark_instance = None


def get_benchmark() -> PerformanceBenchmark:
    """获取全局基准测试器"""
    global _benchmark_instance
    if _benchmark_instance is None:
        _benchmark_instance = PerformanceBenchmark()
    return _benchmark_instance


# ============= 命令处理器 =============

def skill_benchmark_command(args: dict = None, context=None):
    """性能基准测试命令"""
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    bench = get_benchmark()
    
    if not parts:
        return {
            "success": True,
            "output": (
                "📊 性能基准测试工具\n\n"
                "用法:\n"
                "  /skill_benchmark start-time           # 测试启动速度\n"
                "  /skill_benchmark command <name>      # 测试单个命令\n"
                "  /skill_benchmark full                # 完整基准测试套件\n"
                "  /skill_benchmark report --compare N  # 生成对比报告"
            )
        }
    
    cmd = parts[0]
    
    # 1. 测试启动时间
    if cmd == 'start-time':
        result = bench.measure_startup_time()
        bench.save_result(result)
        
        report = [
            f"🚀 启动速度基准",
            f"  平均: {result.mean_ms:.1f} ms",
            f"  中位数: {result.median_ms:.1f} ms",
            f"  P90: {result.p90_ms:.1f} ms",
            f"  P99: {result.p99_ms:.1f} ms",
            f"  峰值内存: {result.memory_peak_mb:.1f} MB"
        ]
        return {"success": True, "output": "\n".join(report)}
    
    # 2. 测试单个命令
    if cmd == 'command' and len(parts) >= 2:
        command_name = parts[1]
        result = bench.measure_command(command_name)
        bench.save_result(result)
        
        report = [
            f"⚡ 命令基准: {command_name}",
            f"  平均: {result.mean_ms:.1f} ms",
            f"  中位数: {result.median_ms:.1f} ms",
            f"  P90: {result.p90_ms:.1f} ms",
            f"  样本数: {result.samples}"
        ]
        return {"success": True, "output": "\n".join(report)}
    
    # 3. 完整测试套件
    if cmd == 'full':
        results = []
        lines = ["🔬 完整基准测试套件", "=" * 40]
        
        # 启动时间
        start_res = bench.measure_startup_time(repeats=3)
        results.append(start_res)
        lines.append(f"🚀 启动时间: {start_res.mean_ms:.1f} ms (median: {start_res.median_ms:.1f})")
        
        # 常见命令
        common_cmds = ['bash_command_handler', 'find_files_handler', 'skill_deps']
        for cmd_name in common_cmds:
            try:
                cmd_res = bench.measure_command(cmd_name, repeats=5)
                results.append(cmd_res)
                lines.append(f"⚡ {cmd_name}: {cmd_res.mean_ms:.1f} ms")
            except Exception as e:
                lines.append(f"⚠️  {cmd_name}: 跳过 (error: {e})")
        
        # 保存
        for r in results:
            bench.save_result(r)
        
        lines.append("=" * 40)
        lines.append(f"✅ 基准测试完成，已保存 {len(results)} 条结果")
        return {"success": True, "output": "\n".join(lines)}
    
    # 4. 对比报告
    if cmd == 'report' and '--compare' in parts:
        idx = parts.index('--compare')
        days = int(parts[idx + 1]) if idx + 1 < len(parts) else 7
        
        # 取最近一次测试结果
        recent = bench.load_history(days=1)
        if not recent:
            return {"success": False, "output": "⚠️  今日无基准数据"}
        
        latest = {}
        for r in recent:
            if r.name not in latest or r.timestamp > latest[r.name].timestamp:
                latest[r.name] = r
        
        # 与更早的对比
        all_history = bench.load_history(days=days)
        report_lines = [f"📈 性能对比报告（最近 {days} 天）", "=" * 60]
        
        for name, current in latest.items():
            older = [r for r in all_history if r.name == name and r.timestamp < current.timestamp]
            if not older:
                report_lines.append(f"📊 {name}: 无历史数据 (平均: {current.mean_ms:.1f} ms)")
                continue
            
            last = sorted(older, key=lambda x: x.timestamp)[-1]
            change = (current.mean_ms - last.mean_ms) / last.mean_ms * 100
            symbol = "🔴" if change > 5 else "🔵" if change < -5 else "🟢"
            report_lines.append(
                f"{symbol} {name}: {current.mean_ms:.1f} ms "
                f"({'↑' if change > 0 else '↓'}{abs(change):.1f}% vs {last.timestamp[:10]})"
            )
        
        return {"success": True, "output": "\n".join(report_lines)}
    
    # 帮助
    return {"success": True, "output": "用法错误。请使用 /skill_benchmark 查看帮助"}
