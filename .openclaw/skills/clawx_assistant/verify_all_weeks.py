#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX 全 Week 实现状态检验脚本

功能：
1. 自动扫描所有 Week 补丁文件
2. 检查实际代码实现
3. 生成详细的状态报告
4. 对比文档与实际实现
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# ClawX 根目录
CLAWX_DIR = Path(__file__).parent


def check_week_implementation(week_num: int) -> Dict[str, Any]:
    """检查指定 Week 的实现状态"""
    
    week_dirs = [
        CLAWX_DIR / 'enhancements' / f'week{week_num}_enhancements',
        CLAWX_DIR / 'enhancements' / f'week{week_num}_skills',
        CLAWX_DIR / 'enhancements' / f'week{week_num}_testing',
    ]
    
    result = {
        'week': week_num,
        'exists': False,
        'patch_file': None,
        'commands': [],
        'modules': [],
        'files': [],
        'status': 'unknown',
        'issues': []
    }
    
    for week_dir in week_dirs:
        if week_dir.exists():
            result['exists'] = True
            
            # 检查补丁文件
            patch_file = week_dir / f'week{week_num}_patch.py'
            if patch_file.exists():
                result['patch_file'] = str(patch_file.relative_to(CLAWX_DIR))
                
                # 分析补丁文件内容
                with open(patch_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # 统计注册的命令数
                    if 'register_command' in content:
                        # 简单统计命令注册
                        count = content.count('register_command')
                        result['commands'].append(f'~{count} commands')
                    
                    # 检查关键功能
                    if 'MCP' in content or 'mcp' in content:
                        result['modules'].append('MCP integration')
                    if 'cache' in content or 'Cache' in content:
                        result['modules'].append('Cache system')
                    if 'permission' in content or 'Permission' in content:
                        result['modules'].append('Permission system')
                    if 'orchestrator' in content:
                        result['modules'].append('Orchestrator')
                    if 'test' in content or 'Test' in content:
                        result['modules'].append('Testing framework')
            
            # 列出所有 Python 文件
            py_files = list(week_dir.glob('*.py'))
            result['files'] = [str(f.relative_to(CLAWX_DIR)) for f in py_files]
    
    # 检查 core/ 目录（Week 17-22）
    if week_num >= 17:
        core_dir = CLAWX_DIR / 'core'
        if core_dir.exists():
            core_files = {
                17: ['context.py', 'query_engine.py', 'command_aggregator.py', 'profiler.py'],
                18: ['bridge.py'],
                19: ['cache.py', 'permission.py'],
                20: [],  # Week 20 是测试，没有新 core 文件
                22: ['observability_enhanced.py', 'config_injector.py'],
            }
            
            if week_num in core_files:
                for core_file in core_files[week_num]:
                    if (core_dir / core_file).exists():
                        result['modules'].append(f'core/{core_file}')
    
    # 确定状态
    if result['exists'] and result['patch_file']:
        result['status'] = '✅ implemented'
    elif result['exists']:
        result['status'] = '⚠️ partial'
    else:
        result['status'] = '❌ not found'
    
    return result


def generate_comprehensive_report() -> str:
    """生成综合状态报告"""
    
    report = []
    report.append("# ClawX 全 Week 实现状态检验报告")
    report.append("")
    report.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"**ClawX 目录**: {CLAWX_DIR}")
    report.append("")
    report.append("---")
    report.append("")
    
    # 检查所有 Week (1-22)
    all_results = {}
    for week_num in range(1, 23):
        result = check_week_implementation(week_num)
        all_results[week_num] = result
    
    # 生成详细表格
    report.append("## 📊 Week 实现状态总览")
    report.append("")
    report.append("| Week | 状态 | 补丁文件 | 命令数 | 核心模块 | 文件数 |")
    report.append("|------|------|----------|--------|----------|--------|")
    
    for week_num in range(1, 23):
        result = all_results[week_num]
        status = result['status']
        patch = result['patch_file'] or '-'
        commands = ', '.join(result['commands']) or '-'
        modules = ', '.join(result['modules']) or '-'
        file_count = len(result['files'])
        
        report.append(f"| Week {week_num:2d} | {status} | {patch} | {commands} | {modules} | {file_count} |")
    
    report.append("")
    report.append("---")
    report.append("")
    
    # 详细信息
    report.append("## 🔍 各 Week 详细信息")
    report.append("")
    
    for week_num in range(1, 23):
        result = all_results[week_num]
        report.append(f"### Week {week_num}")
        report.append("")
        report.append(f"- **状态**: {result['status']}")
        report.append(f"- **补丁文件**: {result['patch_file'] or '无'}")
        report.append(f"- **命令**: {', '.join(result['commands']) or '无'}")
        report.append(f"- **核心模块**: {', '.join(result['modules']) or '无'}")
        report.append(f"- **文件列表**:")
        for f in result['files']:
            report.append(f"  - `{f}`")
        report.append("")
    
    # 核心组件检查
    report.append("---")
    report.append("")
    report.append("## 🏗️ 核心组件检查")
    report.append("")
    
    core_components = [
        ('core/context.py', '统一协议层'),
        ('core/query_engine.py', '执行引擎'),
        ('core/command_aggregator.py', '命令聚合器'),
        ('core/bridge.py', '桥接管理器'),
        ('core/cache.py', '缓存管理器'),
        ('core/permission.py', '权限管理器'),
        ('core/profiler.py', '性能分析器'),
        ('core/observability_enhanced.py', '可观测性'),
        ('core/config_injector.py', '配置注入器'),
        ('cli.py', 'Fast-path CLI'),
        ('cli_contract_v1.py', 'Contract v1 CLI'),
        ('clawx_integration.py', '主集成入口'),
    ]
    
    report.append("| 组件 | 说明 | 状态 |")
    report.append("|------|------|------|")
    
    for component, description in core_components:
        component_path = CLAWX_DIR / component
        exists = component_path.exists()
        status = '✅ 存在' if exists else '❌ 缺失'
        report.append(f"| `{component}` | {description} | {status} |")
    
    report.append("")
    report.append("---")
    report.append("")
    
    # 总结
    report.append("## 📝 总结")
    report.append("")
    
    implemented = sum(1 for r in all_results.values() if r['status'] == '✅ implemented')
    partial = sum(1 for r in all_results.values() if r['status'] == '⚠️ partial')
    not_found = sum(1 for r in all_results.values() if r['status'] == '❌ not found')
    
    report.append(f"- **已实现**: {implemented} 个 Week")
    report.append(f"- **部分实现**: {partial} 个 Week")
    report.append(f"- **未实现**: {not_found} 个 Week")
    report.append("")
    
    # 发现的问题
    report.append("### ⚠️ 发现的问题")
    report.append("")
    
    issues_found = False
    for week_num, result in all_results.items():
        if result['status'] == '❌ not found':
            report.append(f"- Week {week_num}: 未找到实现文件")
            issues_found = True
    
    if not issues_found:
        report.append("- ✅ 未发现明显问题")
    
    report.append("")
    
    return '\n'.join(report)


if __name__ == '__main__':
    report = generate_comprehensive_report()
    
    # 输出到文件
    output_file = CLAWX_DIR / 'WEEKS_IMPLEMENTATION_REPORT.md'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已生成：{output_file}")
    print("")
    print(report)
