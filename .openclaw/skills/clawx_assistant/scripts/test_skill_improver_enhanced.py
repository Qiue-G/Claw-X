#!/usr/bin/env python3
"""
测试增强版 Skill Improver

验证新的分析逻辑：
1. 趋势分析（trending_up, performance_degradation, periodic_command）
2. 命令模式识别（isolated_command, unbalanced_command_family, optimization_candidate）
3. 更精准的建议生成
4. 健康度评分
"""

import sys
import os
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from enhancements.week14_skills.skill_improver import SkillImprover
from enhancements.week14_skills.skill_usage_tracker import SkillUsageTracker
from datetime import datetime, timedelta, timezone

TZ = timezone(timedelta(hours=8))


def test_enhanced_analyzer():
    """测试增强版分析器"""
    print("=" * 80)
    print("测试增强版 Skill Improver")
    print("=" * 80)
    
    # 创建测试用的 tracker
    tracker = SkillUsageTracker(storage_path=Path('/tmp/test-usage-improver.json'))
    
    # 模拟各种场景的使用数据
    now = datetime.now(TZ)
    
    # 场景 1: 慢命令（高频 + 高耗时）
    tracker.data['docker_logs'] = {
        'total': 50,
        'success': 48,
        'fail': 2,
        'total_time_ms': 150000.0,
        'avg_time_ms': 3000.0,
        'last_used': now.isoformat(),
        'history': [
            {'ts': (now - timedelta(minutes=i)).isoformat(), 'success': True, 'time_ms': 3000}
            for i in range(50)
        ]
    }
    
    # 场景 2: 高错误率命令
    tracker.data['git_push'] = {
        'total': 30,
        'success': 15,
        'fail': 15,
        'total_time_ms': 45000.0,
        'avg_time_ms': 1500.0,
        'last_used': now.isoformat(),
        'history': [
            {'ts': (now - timedelta(hours=i)).isoformat(), 'success': i % 2 == 0, 'time_ms': 1500}
            for i in range(30)
        ]
    }
    
    # 场景 3: 新兴热门命令（最近 1 小时频繁使用）
    # 总调用 20 次，其中 18 次在最近 1 小时，2 次在之前
    # 时间跨度：10 小时
    # 历史平均 = 20 / 10 = 2 次/小时
    # 最近 1 小时 = 18 次 > 2 * 1.5 = 3 次 ✓
    tracker.data['memory_search'] = {
        'total': 20,
        'success': 20,
        'fail': 0,
        'total_time_ms': 2000.0,
        'avg_time_ms': 100.0,
        'last_used': now.isoformat(),
        'history': [
            # 2 次在 5-10 小时前（先）
            {'ts': (now - timedelta(hours=i+5)).isoformat(), 'success': True, 'time_ms': 100}
            for i in range(2)
        ] + [
            # 18 次在最近 1 小时（后）
            {'ts': (now - timedelta(minutes=i*3)).isoformat(), 'success': True, 'time_ms': 100}
            for i in range(18)
        ]
    }
    
    # 场景 4: 性能下降命令
    # 历史平均 2500ms，但最近 10 次调用平均 4000ms
    # 需要 recent_day_count >= 5 且最近平均时间 > 历史平均的 1.2 倍
    # 4000 > 2500 * 1.2 = 3000 ✓
    tracker.data['web_fetch'] = {
        'total': 100,
        'success': 95,
        'fail': 5,
        'total_time_ms': 250000.0,
        'avg_time_ms': 2500.0,
        'last_used': now.isoformat(),
        'history': [
            # 之前 90 次较快（2200ms）- 先
            {'ts': (now - timedelta(hours=i+11)).isoformat(), 'success': True, 'time_ms': 2200}
            for i in range(90)
        ] + [
            # 最近 10 次很慢（4000ms），在过去 1 天内 - 后
            {'ts': (now - timedelta(hours=i+1)).isoformat(), 'success': True, 'time_ms': 4000}
            for i in range(10)
        ]
    }
    
    # 场景 5: 孤立命令（低频 + 唯一前缀）
    tracker.data['experimental_feature'] = {
        'total': 2,
        'success': 2,
        'fail': 0,
        'total_time_ms': 200.0,
        'avg_time_ms': 100.0,
        'last_used': (now - timedelta(days=5)).isoformat(),
        'history': [
            {'ts': (now - timedelta(days=i)).isoformat(), 'success': True, 'time_ms': 100}
            for i in range(5, 7)
        ]
    }
    
    # 场景 6: 周期性命令（每周使用，总次数不多）
    # 需要 recent_week_count >= 3 且 recent_day_count <= 1
    tracker.data['weekly_report'] = {
        'total': 6,
        'success': 6,
        'fail': 0,
        'total_time_ms': 6000.0,
        'avg_time_ms': 1000.0,
        'last_used': (now - timedelta(days=2)).isoformat(),
        'history': [
            # 过去 6 周每周一次，最近 1 天没有，但最近 1 周有 1 次
            {'ts': (now - timedelta(weeks=i, days=2)).isoformat(), 'success': True, 'time_ms': 1000}
            for i in range(6)
        ]
    }
    
    # 场景 7: 优化候选（高频 + 中等耗时）
    tracker.data['code_search'] = {
        'total': 80,
        'success': 78,
        'fail': 2,
        'total_time_ms': 80000.0,
        'avg_time_ms': 1000.0,
        'last_used': now.isoformat(),
        'history': [
            {'ts': (now - timedelta(minutes=i)).isoformat(), 'success': True, 'time_ms': 1000}
            for i in range(80)
        ]
    }
    
    # 场景 8: 不平衡命令族（memory_* 系列）
    # memory_search_fast: 100 次，memory_search_slow: 2 次
    # 平均 = 51 次，max = 100, min = 2
    # max > avg * 3 (100 > 153? 不满足)
    # 需要调整数据使差异更大
    tracker.data['memory_search_fast'] = {
        'total': 200,
        'success': 200,
        'fail': 0,
        'total_time_ms': 10000.0,
        'avg_time_ms': 50.0,
        'last_used': now.isoformat(),
        'history': [
            {'ts': (now - timedelta(minutes=i)).isoformat(), 'success': True, 'time_ms': 50}
            for i in range(200)
        ]
    }
    
    tracker.data['memory_search_slow'] = {
        'total': 2,
        'success': 2,
        'fail': 0,
        'total_time_ms': 200.0,
        'avg_time_ms': 100.0,
        'last_used': (now - timedelta(days=3)).isoformat(),
        'history': [
            {'ts': (now - timedelta(days=i)).isoformat(), 'success': True, 'time_ms': 100}
            for i in range(3, 5)
        ]
    }
    
    # 创建 improver 并注入 tracker
    improver = SkillImprover()
    improver.tracker = tracker
    
    # 执行分析
    print("\n执行分析...")
    print("-" * 80)
    result = improver.analyze(
        slow_threshold_ms=1000.0,
        error_rate_threshold=0.2,
        min_calls=2
    )
    
    # 显示结果
    print("\n" + "=" * 80)
    print("分析结果")
    print("=" * 80)
    
    print("\n" + result['summary'])
    
    print("\n" + "=" * 80)
    print("详细建议（前 10 项）")
    print("=" * 80)
    
    for i, rec in enumerate(result['recommendations'][:10], 1):
        print(f"\n{i}. [{rec['priority'].upper()}] {rec['type']} - `{rec['command']}`")
        print(f"   建议：{rec['suggestion']}")
        
        if 'avg_time_ms' in rec:
            print(f"   平均耗时：{rec['avg_time_ms']} ms")
        if 'fail_rate' in rec:
            print(f"   失败率：{rec['fail_rate']}%")
        if 'total_calls' in rec:
            print(f"   总调用次数：{rec['total_calls']}")
        if 'impact_score' in rec:
            print(f"   影响分数：{rec['impact_score']}")
        if 'growth_rate' in rec:
            print(f"   增长率：{rec['growth_rate']}x")
        if 'is_unique_prefix' in rec:
            print(f"   唯一前缀：{rec['is_unique_prefix']}")
    
    # 验证新特性
    print("\n" + "=" * 80)
    print("新特性验证")
    print("=" * 80)
    
    types_found = set(rec['type'] for rec in result['recommendations'])
    
    expected_new_types = [
        'trending_up',
        'performance_degradation',
        'periodic_command',
        'unbalanced_command_family',
        'optimization_candidate'
    ]
    
    print("\n新增分析类型检测:")
    for new_type in expected_new_types:
        status = "✅" if new_type in types_found else "❌"
        print(f"  {status} {new_type}")
    
    # 显示所有检测到的类型
    print(f"\n所有检测到的类型：{sorted(types_found)}")
    
    # 调试输出：显示关键命令的统计数据
    print("\n调试信息:")
    for cmd in ['memory_search', 'web_fetch', 'weekly_report', 'memory_search_fast', 'memory_search_slow']:
        if cmd in tracker.data:
            stats = tracker.data[cmd]
            print(f"  {cmd}: total={stats['total']}, avg_time={stats['avg_time_ms']:.0f}ms, history_count={len(stats['history'])}")
    
    print(f"\n总建议数：{len(result['recommendations'])}")
    print(f"分析命令数：{result['total_analyzed']}")
    print(f"生成时间：{result['generated_at']}")
    
    # 测试 Markdown 导出
    print("\n" + "=" * 80)
    print("测试 Markdown 报告导出")
    print("=" * 80)
    
    export_path = Path('/tmp/test-skill-improver-report.md')
    success = improver.export_markdown_report(export_path)
    
    if success:
        print(f"✅ 报告已导出：{export_path}")
        print(f"\n报告预览（前 30 行）:")
        print("-" * 80)
        with open(export_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                if i <= 30:
                    print(line, end='')
                else:
                    break
        print("-" * 80)
    else:
        print("❌ 导出失败")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)
    
    return result


if __name__ == '__main__':
    test_enhanced_analyzer()
