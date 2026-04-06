# -*- coding: utf-8 -*-
"""
ClawX Core - Performance Baseline Generator (Week 21 Day 5)
Generates comparable performance baseline files for CI/CD regression testing.

Week 21 Day 5 职责:
- 定义 3 类基线指标：cold start / suite runtime / top N slow commands
- 输出标准化基线 JSON 文件
- 支持基线对比和差异检测
"""

import json
import os
import time
import platform
import sys
from typing import Dict, List, Optional, Any
from datetime import datetime


class PerformanceBaseline:
    """
    性能基线生成器
    
    用途：
    - 记录当前系统性能快照
    - 作为后续 CI/CD 回归测试的基准
    - 检测性能退化或优化效果
    """

    BASELINE_VERSION = "v1.0"
    DEFAULT_BASELINE_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        'data',
        'performance_baseline.json'
    )

    def __init__(self, baseline_path: Optional[str] = None):
        self.baseline_path = baseline_path or self.DEFAULT_BASELINE_PATH
        self.metrics = {}
        self.start_time = None

    def record_cold_start(self):
        """记录冷启动时间（应在 Assistant 初始化后调用）"""
        if self.start_time is not None:
            cold_start_ms = int((time.time() - self.start_time) * 1000)
            self.metrics['cold_start_ms'] = cold_start_ms
            print(f"❄️ [Baseline] Cold start: {cold_start_ms}ms")

    def set_start_time(self):
        """设置基准时间点"""
        self.start_time = time.time()

    def record_suite_runtime(self, suite_name: str, duration_ms: int, 
                            passed: int, failed: int, total: int):
        """记录测试套件运行时间"""
        key = f'suite_{suite_name}'
        
        if key not in self.metrics:
            self.metrics[key] = {}
            
        self.metrics[key].update({
            'duration_ms': duration_ms,
            'passed': passed,
            'failed': failed,
            'total': total,
            'success_rate': round(passed / total * 100, 2) if total > 0 else 0,
            'recorded_at': datetime.now().isoformat()
        })
        
        print(f"📊 [Baseline] {suite_name}: {duration_ms}ms ({passed}/{total})")

    def record_command_performance(self, command_name: str, duration_ms: int, 
                                  success: bool, cache_hit: bool = False):
        """
        记录单个命令的性能数据
        
        Args:
            command_name: 命令名称
            duration_ms: 执行耗时（毫秒）
            success: 是否成功
            cache_hit: 是否命中缓存
        """
        key = 'command_metrics'
        
        if key not in self.metrics:
            self.metrics[key] = {}
            
        if command_name not in self.metrics[key]:
            self.metrics[key][command_name] = {
                'executions': 0,
                'total_duration_ms': 0,
                'min_ms': float('inf'),
                'max_ms': 0,
                'successes': 0,
                'failures': 0,
                'cache_hits': 0,
                'cache_misses': 0,
            }
        
        cmd_stats = self.metrics[key][command_name]
        cmd_stats['executions'] += 1
        cmd_stats['total_duration_ms'] += duration_ms
        cmd_stats['min_ms'] = min(cmd_stats['min_ms'], duration_ms)
        cmd_stats['max_ms'] = max(cmd_stats['max_ms'], duration_ms)
        
        if success:
            cmd_stats['successes'] += 1
        else:
            cmd_stats['failures'] += 1
            
        if cache_hit:
            cmd_stats['cache_hits'] += 1
        else:
            cmd_stats['cache_misses'] += 1

    def record_cache_performance(self, cache_stats: Dict):
        """记录缓存整体性能"""
        self.metrics['cache_performance'] = {
            'overall_hit_ratio': cache_stats.get('overall_hit_ratio', 0),
            'total_requests': cache_stats.get('total_requests', 0),
            'total_hits': cache_stats.get('total_hits', 0),
            'total_misses': cache_stats.get('total_misses', 0),
            'commands_with_cache': cache_stats.get('total_commands', 0),
        }

    def get_top_slow_commands(self, n: int = 10) -> List[Dict]:
        """
        获取 Top N 最慢命令
        
        Returns:
            List[Dict]: 排序后的命令列表
              - name: 命令名称
          - avg_ms: 平均耗时
          - max_ms: 最大耗时
          - executions: 执行次数
          - success_rate: 成功率
        """
        cmd_metrics = self.metrics.get('command_metrics', {})
        
        results = []
        for cmd_name, stats in cmd_metrics.items():
            executions = stats.get('executions', 0)
            if executions == 0:
                continue
                
            avg_ms = round(stats['total_duration_ms'] / executions, 2)
            success_rate = round(
                stats['successes'] / executions * 100, 2
            ) if executions > 0 else 0
            
            results.append({
                'name': cmd_name,
                'avg_ms': avg_ms,
                'min_ms': stats['min_ms'] if stats['min_ms'] != float('inf') else 0,
                'max_ms': stats['max_ms'],
                'executions': executions,
                'successes': stats['successes'],
                'failures': stats['failures'],
                'success_rate': success_rate,
                'cache_hits': stats.get('cache_hits', 0),
                'cache_misses': stats.get('cache_misses', 0),
            })

        results.sort(key=lambda x: x['avg_ms'], reverse=True)
        return results[:n]

    def generate_baseline(self) -> Dict:
        """
        生成完整的性能基线字典
        
        Returns:
            Dict: 标准化的基线数据结构
        """
        top_slow = self.get_top_slow_commands(10)
        
        # 计算总体统计
        all_cmd_metrics = self.metrics.get('command_metrics', {})
        total_executions = sum(s.get('executions', 0) for s in all_cmd_metrics.values())
        total_successes = sum(s.get('successes', 0) for s in all_cmd_metrics.values())
        overall_success_rate = round(
            total_successes / total_executions * 100, 2
        ) if total_executions > 0 else 0

        baseline = {
            'baseline_version': self.BASELINE_VERSION,
            'generated_at': datetime.now().isoformat(),
            'environment': {
                'python_version': sys.version.split()[0],
                'platform': platform.platform(),
                'architecture': platform.machine(),
            },
            'summary': {
                'cold_start_ms': self.metrics.get('cold_start_ms'),
                'total_commands_tracked': len(all_cmd_metrics),
                'total_executions': total_executions,
                'overall_success_rate': overall_success_rate,
            },
            'suite_metrics': {k: v for k, v in self.metrics.items() 
                           if k.startswith('suite_')},
            'cache_performance': self.metrics.get('cache_performance', {}),
            'top_slow_commands': top_slow,
            'all_command_metrics': all_cmd_metrics,
        }

        return baseline

    def save_baseline(self, path: Optional[str] = None) -> str:
        """
        保存基线到文件
        
        Args:
            path: 文件路径（默认使用初始化路径）
            
        Returns:
            str: 保存的文件路径
        """
        baseline = self.generate_baseline()
        filepath = path or self.baseline_path
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(baseline, f, ensure_ascii=False, indent=2)

        print(f"💾 [Baseline Saved] {filepath}")
        print(f"   Commands tracked: {baseline['summary']['total_commands_tracked']}")
        print(f"   Total executions: {baseline['summary']['total_executions']}")
        
        return filepath

    @staticmethod
    def load_baseline(path: str) -> Optional[Dict]:
        """加载已有的基线文件"""
        if not os.path.exists(path):
            return None
            
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    @staticmethod
    def compare_baselines(baseline_old: Dict, baseline_new: Dict) -> Dict:
        """
        对比两个基线，检测性能变化
        
        Args:
            baseline_old: 旧基线
            baseline_new: 新基线
            
        Returns:
            Dict: 差异报告
              - regression: 性能退化的命令列表
          - improvement: 性能优化的命令列表
          - summary: 总体变化摘要
        """
        report = {
            'comparison_time': datetime.now().isoformat(),
            'old_baseline': baseline_old.get('generated_at'),
            'new_baseline': baseline_new.get('generated_at'),
            'regression': [],
            'improvement': [],
            'summary': {},
        }

        old_summary = baseline_old.get('summary', {})
        new_summary = baseline_new.get('summary', {})

        # 对比冷启动时间
        if old_summary.get('cold_start_ms') and new_summary.get('cold_start_ms'):
            cold_diff = new_summary['cold_start_ms'] - old_summary['cold_start_ms']
            report['summary']['cold_start_diff_ms'] = cold_diff
            report['summary']['cold_start_change_pct'] = round(
                cold_diff / old_summary['cold_start_ms'] * 100, 2
            ) if old_summary['cold_start_ms'] > 0 else 0

        # 对比成功率
        if old_summary.get('overall_success_rate') and new_summary.get('overall_success_rate'):
            rate_diff = new_summary['overall_success_rate'] - old_summary['overall_success_rate']
            report['summary']['success_rate_diff_pct'] = rate_diff

        # 对比每个命令的性能
        old_cmds = baseline_old.get('all_command_metrics', {})
        new_cmds = baseline_new.get('all_command_metrics', {})

        common_commands = set(old_cmds.keys()) & set(new_cmds.keys())

        for cmd_name in common_commands:
            old_stats = old_cmds[cmd_name]
            new_stats = new_cmds[cmd_name]

            old_avg = old_stats['total_duration_ms'] / max(old_stats['executions'], 1)
            new_avg = new_stats['total_duration_ms'] / max(new_stats['executions'], 1)

            change_pct = ((new_avg - old_avg) / max(old_avg, 1)) * 100

            if abs(change_pct) > 10:  # 变化超过 10% 才记录
                entry = {
                    'command': cmd_name,
                    'old_avg_ms': round(old_avg, 2),
                    'new_avg_ms': round(new_avg, 2),
                    'change_pct': round(change_pct, 2),
                }

                if change_pct > 0:
                    report['regression'].append(entry)
                else:
                    report['improvement'].append(entry)

        # 按变化程度排序
        report['regression'].sort(key=lambda x: x['change_pct'], reverse=True)
        report['improvement'].sort(key=lambda x: x['change_pct'])

        return report

    def generate_comparison_report(self, old_path: str, new_path: str) -> str:
        """
        生成人类可读的对比报告
        
        Args:
            old_path: 旧基线路径
            new_path: 新基线路径
            
        Returns:
            str: 格式化报告文本
        """
        old_baseline = self.load_baseline(old_path)
        new_baseline = self.load_baseline(new_path)

        if not old_baseline or not new_baseline:
            return "Error: Cannot load baseline files"

        comparison = self.compare_baselines(old_baseline, new_baseline)

        lines = []
        lines.append("=" * 70)
        lines.append("📊 Performance Regression Report (Week 21)")
        lines.append("=" * 70)
        lines.append(f"\n📅 Old Baseline: {comparison['old_baseline']}")
        lines.append(f"📅 New Baseline: {comparison['new_baseline']}")

        summary = comparison['summary']
        if 'cold_start_diff_ms' in summary:
            direction = "⬆️ Slower" if summary['cold_start_diff_ms'] > 0 else "⬇️ Faster"
            lines.append(f"\n❄️ Cold Start: {direction} ({summary['cold_start_diff_ms']:+d}ms, {summary['cold_start_change_pct']:+.1f}%)")

        if 'success_rate_diff_pct' in summary:
            direction = "⬆️ Better" if summary['success_rate_diff_pct'] > 0 else "⬇️ Worse"
            lines.append(f"✅ Success Rate: {direction} ({summary['success_rate_diff_pct']:+.1f}%)")

        if comparison['regression']:
            lines.append(f"\n⚠️ Regressions (Performance Degradation):")
            lines.append("-" * 50)
            for entry in comparison['regression'][:10]:
                lines.append(f"  {entry['command']}: "
                           f"{entry['old_avg_ms']}ms → {entry['new_avg_ms']}ms "
                           f"({entry['change_pct']:+.1f}%)")

        if comparison['improvement']:
            lines.append(f"\n✨ Improvements (Performance Gains):")
            lines.append("-" * 50)
            for entry in comparison['improvement'][:10]:
                lines.append(f"  {entry['command']}: "
                           f"{entry['old_avg_ms']}ms → {entry['new_avg_ms']}ms "
                           f"({entry['change_pct']:+.1f}%)")

        if not comparison['regression'] and not comparison['improvement']:
            lines.append("\n✅ No significant performance changes detected (>10%)")

        lines.append("\n" + "=" * 70)
        return "\n".join(lines)
