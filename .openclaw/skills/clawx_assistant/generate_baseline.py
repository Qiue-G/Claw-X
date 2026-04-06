#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 21 Day 5: Performance Baseline Generator & Test Script

功能：
1. 初始化 ClawX Assistant（记录冷启动时间）
2. 执行一系列命令（记录每个命令的性能）
3. 运行 full_integration 测试套件
4. 生成性能基线 JSON 文件
5. 可选：与已有基线对比，检测性能变化
"""

import sys
import os
import time
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.baseline import PerformanceBaseline


def run_baseline_generation(args):
    """运行基线生成流程"""
    print("=" * 70)
    print("🚀 Week 21 Day 5: Performance Baseline Generation")
    print("=" * 70)
    
    # Step 1: 记录冷启动时间
    print("\n❄️ Step 1: Measuring cold start time...")
    
    from core.baseline import PerformanceBaseline
    temp_baseline = PerformanceBaseline()
    temp_baseline.set_start_time()
    
    from clawx_integration import ClawXAssistant
    
    agent = ClawXAssistant()
    
    # 使用 Agent 内部的 baseline 记录器（确保数据一致性）
    baseline = agent.command_system.baseline
    baseline.metrics.update(temp_baseline.metrics)
    # 传递 start_time 以便正确计算冷启动时间
    baseline.start_time = temp_baseline.start_time
    baseline.record_cold_start()
    
    # Step 2: 执行一系列命令收集性能数据
    print("\n📊 Step 2: Collecting command performance data...")
    
    test_commands = [
        ('git_status_handler', {}, False),
        ('find_files_handler', {'pattern': '*.py'}, False),
        ('usage_stats', {}, False),
    ]
    
    # 危险命令需要确认
    dangerous_commands = [
        ('bash_command_handler', {'cmd': 'echo "test"'}, True),
    ]
    
    for cmd_name, cmd_args, needs_confirmed in test_commands:
        try:
            ctx = {'confirmed': True} if needs_confirmed else {}
            contract = agent.command_system.execute_contract(cmd_name, cmd_args, ctx)
            
            meta = contract.get('meta', {})
            duration_ms = meta.get('duration_ms', 0)
            success = contract.get('success', False)
            cache_hit = meta.get('cache_hit', False)
            
            print(f"  ✅ {cmd_name}: {duration_ms}ms (success={success}, cache_hit={cache_hit})")
            
            # 第二次执行以测试缓存
            if meta.get('cache_enabled'):
                contract2 = agent.command_system.execute_contract(cmd_name, cmd_args, ctx)
                meta2 = contract2.get('meta', {})
                
        except Exception as e:
            print(f"  ❌ {cmd_name}: Error - {str(e)}")

    # Step 3: 记录缓存统计（从 CacheManager 获取真实数据）
    print("\n💾 Step 3: Recording cache performance...")
    cache_manager_stats = agent.command_system.cache.get_stats()
    
    # 转换为 baseline 需要的格式
    cache_stats = {
        'overall_hit_ratio': cache_manager_stats.get('hit_ratio', 0),
        'total_requests': cache_manager_stats.get('total_requests', 0),
        'total_hits': cache_manager_stats.get('total_hits', 0),
        'total_misses': cache_manager_stats.get('total_misses', 0),
        'commands_with_cache': len(cache_manager_stats.get('commands_cached', [])),
    }
    
    baseline.record_cache_performance(cache_stats)
    
    print(f"   Cache hit ratio: {cache_stats.get('overall_hit_ratio', 0)}%")
    print(f"   Total requests: {cache_stats.get('total_requests', 0)}")
    print(f"   Total hits: {cache_stats.get('total_hits', 0)}")

    # Step 4: 保存基线文件
    print("\n💾 Step 4: Saving baseline...")
    output_path = args.output or None
    saved_path = baseline.save_baseline(output_path)
    
    # Step 5: 显示摘要
    print("\n📈 Baseline Summary:")
    print("-" * 50)
    
    generated_baseline = baseline.generate_baseline()
    summary = generated_baseline['summary']
    
    print(f"Cold Start: {summary.get('cold_start_ms')}ms")
    print(f"Commands Tracked: {summary.get('total_commands_tracked')}")
    print(f"Total Executions: {summary.get('total_executions')}")
    print(f"Overall Success Rate: {summary.get('overall_success_rate')}%")
    
    top_slow = generated_baseline['top_slow_commands'][:5]
    if top_slow:
        print(f"\nTop 5 Slow Commands:")
        for i, cmd in enumerate(top_slow, 1):
            print(f"  {i}. {cmd['name']}: avg={cmd['avg_ms']}ms "
                  f"(max={cmd['max_ms']}ms, n={cmd['executions']})")
    
    cache_perf = generated_baseline.get('cache_performance', {})
    if cache_perf:
        print(f"\nCache Performance:")
        print(f"  Hit Ratio: {cache_perf.get('overall_hit_ratio', 0)}%")
        print(f"  Total Hits: {cache_perf.get('total_hits', 0)}")
        print(f"  Total Misses: {cache_perf.get('total_misses', 0)}")
    
    print("\n" + "=" * 70)
    print(f"✅ Baseline generated successfully!")
    print(f"📁 File: {saved_path}")
    print("=" * 70)


def run_baseline_comparison(args):
    """运行基线对比"""
    print("=" * 70)
    print("📊 Week 21 Day 5: Performance Baseline Comparison")
    print("=" * 70)
    
    old_path = args.old_baseline
    new_path = args.new_baseline
    
    if not os.path.exists(old_path):
        print(f"❌ Error: Old baseline not found: {old_path}")
        return
        
    if not os.path.exists(new_path):
        print(f"❌ Error: New baseline not found: {new_path}")
        return
    
    baseline = PerformanceBaseline()
    report = baseline.generate_comparison_report(old_path, new_path)
    
    print(report)
    
    # 可选：保存报告到文件
    if args.report:
        with open(args.report, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n📁 Report saved to: {args.report}")


def main():
    parser = argparse.ArgumentParser(
        description='Week 21 Day 5: Performance Baseline Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 生成新的性能基线
  python3 generate_baseline.py --generate
  
  # 生成并指定输出路径
  python3 generate_baseline.py --generate --output my_baseline.json
  
  # 对比两个基线
  python3 generate_baseline.py --compare --old baseline_old.json --new baseline_new.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # Generate 子命令
    gen_parser = subparsers.add_parser('generate', help='生成新的性能基线')
    gen_parser.add_argument('--output', '-o', 
                           help='输出文件路径（默认：data/performance_baseline.json）')
    
    # Compare 子命令
    cmp_parser = subparsers.add_parser('compare', help='对比两个性能基线')
    cmp_parser.add_argument('--old', dest='old_baseline',
                          required=True, help='旧基线路径')
    cmp_parser.add_argument('--new', dest='new_baseline',
                          required=True, help='新基线路径')
    cmp_parser.add_argument('--report', '-r',
                          help='对比报告输出路径（可选）')
    
    args = parser.parse_args()
    
    if args.command == 'generate':
        run_baseline_generation(args)
    elif args.command == 'compare':
        run_baseline_comparison(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
