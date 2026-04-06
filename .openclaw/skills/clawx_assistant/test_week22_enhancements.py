#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Week 22 完善项验证测试

测试：
1. JSONL 日志记录
2. Metrics snapshot 导出
3. OpenClaw config 注入
"""

import sys
import os
import json
import tempfile
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

def test_jsonl_logger():
    """测试 JSONL 日志记录"""
    print("\n=== 测试 JSONL 日志记录 ===")
    
    from core.observability_enhanced import JSONLLogger
    
    # 创建临时日志目录
    with tempfile.TemporaryDirectory() as tmpdir:
        logger = JSONLLogger(log_dir=tmpdir, log_to_stdout=True)
        
        # 测试命令执行日志
        logger.command_execution(
            trace_id='test_trace_001',
            command='bash_command_handler',
            duration_ms=123.45,
            success=True,
            meta={'cache_hit': False}
        )
        
        # 测试技能调用日志
        logger.skill_invocation(
            trace_id='test_trace_002',
            skill_name='test_skill',
            duration_ms=67.89,
            success=True,
            cache_hit=True
        )
        
        # 测试错误日志
        logger.error(
            event='test_error',
            trace_id='test_trace_003',
            error='Test error message'
        )
        
        # 验证日志文件
        import glob
        log_files = glob.glob(os.path.join(tmpdir, '*.jsonl'))
        if log_files:
            print(f"✅ 日志文件已创建：{log_files[0]}")
            with open(log_files[0], 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"✅ 日志条目数：{len(lines)}")
                for i, line in enumerate(lines, 1):
                    entry = json.loads(line)
                    print(f"  [{i}] {entry['event']}: trace_id={entry['trace_id']}")
        else:
            print("❌ 日志文件未创建")
            return False
    
    return True


def test_metrics_snapshot():
    """测试 Metrics snapshot 导出"""
    print("\n=== 测试 Metrics Snapshot 导出 ===")
    
    from core.observability_enhanced import MetricsSnapshot
    
    metrics = MetricsSnapshot()
    
    # 记录一些命令执行
    metrics.record_command('bash_command_handler', 100.0, True, cache_hit=False)
    metrics.record_command('bash_command_handler', 50.0, True, cache_hit=True)
    metrics.record_command('git_status', 30.0, True, cache_hit=False)
    metrics.record_error('Test error', {'command': 'test'})
    
    # 导出快照
    snapshot = metrics.get_snapshot()
    
    print(f"✅ 命令统计：{len(snapshot['commands'])} 个命令")
    print(f"✅ 缓存命中率：{snapshot['cache_stats']['hit_rate']*100:.1f}%")
    print(f"✅ 错误数：{len(snapshot['errors'])}")
    print(f"✅ 运行时长：{snapshot['uptime_seconds']:.2f}s")
    
    # 导出到临时文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        filepath = f.name
    
    try:
        metrics.export_to_file(filepath)
        print(f"✅ 快照已导出到：{filepath}")
        
        # 验证导出文件
        with open(filepath, 'r', encoding='utf-8') as f:
            exported = json.load(f)
            if 'commands' in exported and 'cache_stats' in exported:
                print("✅ 导出文件格式正确")
            else:
                print("❌ 导出文件格式错误")
                return False
    finally:
        os.unlink(filepath)
    
    return True


def test_config_injector():
    """测试 OpenClaw config 注入"""
    print("\n=== 测试 OpenClaw Config 注入 ===")
    
    from core.config_injector import OpenClawConfigInjector
    
    # 清除全局缓存
    import core.config_injector
    core.config_injector._global_injector = None
    
    # 设置环境变量
    test_config = {
        'cache': {
            'enabled': False,
            'default_ttl_seconds': 600,
            'whitelist': ['git status', 'ls']
        },
        'permission': {
            'auto_confirm': ['git status'],
            'require_confirmation': ['rm']
        }
    }
    
    os.environ['OPENCLAW_CONFIG'] = json.dumps(test_config)
    
    # 创建注入器
    injector = OpenClawConfigInjector()
    config = injector.get_config()
    
    # 验证配置注入
    if config['cache']['enabled'] == False:
        print("✅ 缓存配置注入成功：enabled=False")
    else:
        print("❌ 缓存配置注入失败")
        return False
    
    if config['cache']['default_ttl_seconds'] == 600:
        print("✅ 缓存 TTL 配置注入成功：600s")
    else:
        print("❌ 缓存 TTL 配置注入失败")
        return False
    
    if 'git status' in config['cache']['whitelist']:
        print("✅ 缓存白名单注入成功")
    else:
        print("❌ 缓存白名单注入失败")
        return False
    
    if injector.is_auto_confirm('git status'):
        print("✅ 权限配置注入成功：git status 自动确认")
    else:
        print("❌ 权限配置注入失败")
        return False
    
    if injector.requires_confirmation('rm'):
        print("✅ 权限配置注入成功：rm 需要确认")
    else:
        print("❌ 权限配置注入失败")
        return False
    
    # 清理环境变量
    del os.environ['OPENCLAW_CONFIG']
    
    return True


def test_config_priority():
    """测试配置优先级"""
    print("\n=== 测试配置优先级 ===")
    
    from core.config_injector import OpenClawConfigInjector
    
    # 清除全局缓存
    import core.config_injector
    core.config_injector._global_injector = None
    
    # 设置默认配置
    default_config = {
        'cache': {
            'enabled': True,
            'default_ttl_seconds': 300
        }
    }
    
    # 设置环境变量（高优先级）
    env_config = {
        'cache': {
            'enabled': False
        }
    }
    os.environ['OPENCLAW_CONFIG'] = json.dumps(env_config)
    
    injector = OpenClawConfigInjector()
    config = injector.get_config()
    
    # 验证优先级：环境变量 > 默认值
    if config['cache']['enabled'] == False:
        print("✅ 配置优先级正确：环境变量覆盖默认值")
    else:
        print("❌ 配置优先级错误")
        return False
    
    if config['cache']['default_ttl_seconds'] == 300:
        print("✅ 配置合并正确：未设置的字段保留默认值")
    else:
        print("❌ 配置合并错误")
        return False
    
    # 清理环境变量
    del os.environ['OPENCLAW_CONFIG']
    
    return True


def main():
    """运行所有测试"""
    print("=" * 60)
    print("Week 22 完善项验证测试")
    print("=" * 60)
    
    results = {
        'JSONL 日志': test_jsonl_logger(),
        'Metrics Snapshot': test_metrics_snapshot(),
        'Config 注入': test_config_injector(),
        'Config 优先级': test_config_priority()
    }
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n总计：{passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有 Week 22 完善项验证通过！")
        return 0
    else:
        print(f"\n⚠️ 有 {total - passed} 项测试失败")
        return 1


if __name__ == '__main__':
    sys.exit(main())
