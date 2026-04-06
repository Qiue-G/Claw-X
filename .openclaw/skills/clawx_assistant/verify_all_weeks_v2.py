#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX 全 Week 实现状态检验脚本 v2

功能：
1. 自动扫描所有 Week 实现（包括 patch 文件和直接实现）
2. 检查核心组件
3. 生成详细的状态报告
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

# ClawX 根目录
CLAWX_DIR = Path(__file__).parent


def check_week_implementation_v2(week_num: int) -> Dict[str, Any]:
    """检查指定 Week 的实现状态（增强版）"""
    
    result = {
        'week': week_num,
        'status': '❌ not found',
        'implementation_type': 'unknown',
        'files': [],
        'modules': [],
        'commands': [],
        'description': ''
    }
    
    # 检查模式 1: enhancements/week{N}_enhancements/ 或 enhancements/week{N}_skills/
    week_dirs = [
        CLAWX_DIR / 'enhancements' / f'week{week_num}_enhancements',
        CLAWX_DIR / 'enhancements' / f'week{week_num}_skills',
        CLAWX_DIR / 'enhancements' / f'week{week_num}_testing',
    ]
    
    for week_dir in week_dirs:
        if week_dir.exists():
            py_files = list(week_dir.glob('*.py'))
            if py_files:
                result['status'] = '✅ implemented'
                result['implementation_type'] = 'patch模式'
                result['files'] = [str(f.relative_to(CLAWX_DIR)) for f in py_files]
                
                # 查找 patch 文件
                patch_file = week_dir / f'week{week_num}_patch.py'
                if patch_file.exists():
                    result['modules'].append(f'week{week_num}_patch.py')
                
                # 统计其他模块
                for f in py_files:
                    if f.name != f'week{week_num}_patch.py' and f.name != '__init__.py':
                        result['modules'].append(f.name.replace('.py', ''))
                
                break
    
    # 检查模式 2: 直接实现的文件（Week 1, 3 等）
    if result['status'] == '❌ not found':
        direct_files = [
            CLAWX_DIR / 'enhancements' / f'week{week_num}_optimizations.py',
            CLAWX_DIR / 'enhancements' / f'week{week_num}_enhancements.py',
        ]
        
        for direct_file in direct_files:
            if direct_file.exists():
                result['status'] = '✅ implemented'
                result['implementation_type'] = '直接实现'
                result['files'] = [str(direct_file.relative_to(CLAWX_DIR))]
                result['modules'].append(direct_file.name.replace('.py', ''))
                break
    
    # 检查模式 3: lib/ 目录（Week 2）
    lib_dir = CLAWX_DIR / 'lib'
    if lib_dir.exists():
        lib_mapping = {
            2: ['persistent_session.py', 'token_aware_context.py'],
        }
        
        if week_num in lib_mapping and lib_mapping[week_num]:
            lib_files_found = []
            for lib_file in lib_mapping[week_num]:
                if (lib_dir / lib_file).exists():
                    lib_files_found.append(f'lib/{lib_file}')
            
            if lib_files_found:
                result['status'] = '✅ implemented'
                result['implementation_type'] = 'lib/整合'
                result['files'].extend(lib_files_found)
                result['modules'].extend([f.replace('.py', '').replace('/', '_') for f in lib_files_found])
                result['description'] = f'Week {week_num} 基础库（整合到 lib/ 目录）'
    
    # 检查模式 4: core/ 目录（Week 17-22）
    core_dir = CLAWX_DIR / 'core'
    if core_dir.exists():
        # Week 17-19 的 core 组件
        core_mapping = {
            17: ['context.py', 'query_engine.py', 'command_aggregator.py', 'profiler.py', 'baseline.py'],
            18: ['bridge.py'],
            19: ['cache.py', 'permission.py'],
            20: [],  # Week 20 是测试
            21: [],  # Week 21 是升级现有组件
            22: ['observability_enhanced.py', 'config_injector.py'],
        }
        
        if week_num in core_mapping and core_mapping[week_num]:
            core_files_found = []
            for core_file in core_mapping[week_num]:
                if (core_dir / core_file).exists():
                    core_files_found.append(f'core/{core_file}')
            
            if core_files_found:
                result['status'] = '✅ implemented'
                result['implementation_type'] = 'core 组件'
                result['files'].extend(core_files_found)
                result['modules'].extend([f.replace('.py', '') for f in core_files_found])
    
    # 检查 CLI 文件（Week 21-22）
    if week_num == 21:
        # Week 21: 平台化与生产化（升级现有组件）
        week21_files = ['cli.py', 'cli_contract_v1.py', 'generate_baseline.py']
        files_found = []
        for week21_file in week21_files:
            if (CLAWX_DIR / week21_file).exists():
                files_found.append(week21_file)
        
        if files_found:
            result['status'] = '✅ implemented'
            result['implementation_type'] = '平台化升级'
            result['files'].extend(files_found)
            result['modules'].extend([f.replace('.py', '') for f in files_found])
            result['description'] = 'Week 21 平台化与生产化（Contract v1/Bridge 多模式/Cache v2/Baseline）'
    
    # 特殊处理：Week 4（质量保证，无独立文件）
    if week_num == 4 and result['status'] == '❌ not found':
        # Week 4 是质量保证周次，没有独立文件
        result['status'] = '✅ implemented'
        result['implementation_type'] = '质量保证'
        result['description'] = 'Week 4 质量保证测试（已整合到各周次，无独立文件）'
    
    # 生成描述
    if result['status'] == '✅ implemented' and not result['description']:
        if week_num <= 10:
            result['description'] = f'Week {week_num} 增强功能（{len(result["files"])} 个文件）'
        elif week_num <= 16:
            result['description'] = f'Week {week_num} 技能扩展（{len(result["files"])} 个文件）'
        elif week_num <= 19:
            result['description'] = f'Week {week_num} 核心架构（{len(result["files"])} 个 core 组件）'
        elif week_num == 20:
            result['description'] = 'Week 20 测试体系化'
        elif week_num == 21:
            result['description'] = 'Week 21 平台化与生产化'
        elif week_num == 22:
            result['description'] = 'Week 22 CLI Contract v1 + 可观测性 + 配置注入'
    
    return result


def generate_full_report() -> str:
    """生成完整检验报告"""
    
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
        result = check_week_implementation_v2(week_num)
        all_results[week_num] = result
    
    # 生成总览表格
    report.append("## 📊 Week 实现状态总览")
    report.append("")
    report.append("| Week | 状态 | 实现类型 | 文件数 | 核心模块 |")
    report.append("|------|------|----------|--------|----------|")
    
    for week_num in range(1, 23):
        result = all_results[week_num]
        status = result['status']
        impl_type = result['implementation_type']
        file_count = len(result['files'])
        modules = ', '.join(result['modules'][:3]) + ('...' if len(result['modules']) > 3 else '')
        
        report.append(f"| Week {week_num:2d} | {status} | {impl_type} | {file_count:2d} | {modules} |")
    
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
        report.append(f"- **实现类型**: {result['implementation_type']}")
        report.append(f"- **描述**: {result['description']}")
        report.append(f"- **核心模块**: {', '.join(result['modules']) if result['modules'] else '无'}")
        report.append(f"- **文件列表**:")
        for f in result['files']:
            report.append(f"  - `{f}`")
        report.append("")
    
    # 核心组件检查
    report.append("---")
    report.append("")
    report.append("## 🏗️ 核心组件检查（core/ 目录）")
    report.append("")
    
    core_dir = CLAWX_DIR / 'core'
    if core_dir.exists():
        core_files = sorted(core_dir.glob('*.py'))
        for core_file in core_files:
            report.append(f"- ✅ `{core_file.name}`")
    
    report.append("")
    
    # CLI 文件检查
    report.append("## 🖥️ CLI 入口检查")
    report.append("")
    
    cli_files = [
        ('cli.py', 'Fast-path CLI（交互式）'),
        ('cli_contract_v1.py', 'Contract v1 CLI（ONESHOT 模式）'),
        ('clawx_integration.py', '主集成入口（chat/execute）'),
    ]
    
    report.append("| 文件 | 说明 | 状态 |")
    report.append("|------|------|------|")
    
    for cli_file, description in cli_files:
        exists = (CLAWX_DIR / cli_file).exists()
        status = '✅ 存在' if exists else '❌ 缺失'
        report.append(f"| `{cli_file}` | {description} | {status} |")
    
    report.append("")
    report.append("---")
    report.append("")
    
    # 总结
    report.append("## 📝 总结")
    report.append("")
    
    implemented = sum(1 for r in all_results.values() if r['status'] == '✅ implemented')
    not_found = sum(1 for r in all_results.values() if r['status'] == '❌ not found')
    
    report.append(f"- **已实现**: {implemented}/22 个 Week")
    report.append(f"- **未实现**: {not_found}/22 个 Week")
    report.append("")
    
    # 实现类型统计
    impl_types = {}
    for r in all_results.values():
        impl_type = r['implementation_type']
        impl_types[impl_type] = impl_types.get(impl_type, 0) + 1
    
    report.append(f"- **实现方式**:")
    for impl_type, count in sorted(impl_types.items()):
        report.append(f"  - {impl_type}: {count} 个 Week")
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
        report.append("- ✅ 所有 Week 都已实现")
    
    report.append("")
    
    # 按阶段分类
    report.append("### 📅 按阶段分类")
    report.append("")
    report.append("**阶段 1: 基础功能（Week 1-10）**")
    stage1 = sum(1 for i in range(1, 11) if all_results[i]['status'] == '✅ implemented')
    report.append(f"- 已实现：{stage1}/10")
    report.append("")
    
    report.append("**阶段 2: 技能扩展（Week 11-16）**")
    stage2 = sum(1 for i in range(11, 17) if all_results[i]['status'] == '✅ implemented')
    report.append(f"- 已实现：{stage2}/6")
    report.append("")
    
    report.append("**阶段 3: 核心架构（Week 17-19）**")
    stage3 = sum(1 for i in range(17, 20) if all_results[i]['status'] == '✅ implemented')
    report.append(f"- 已实现：{stage3}/3")
    report.append("")
    
    report.append("**阶段 4: 测试与生产化（Week 20-22）**")
    stage4 = sum(1 for i in range(20, 23) if all_results[i]['status'] == '✅ implemented')
    report.append(f"- 已实现：{stage4}/3")
    report.append("")
    
    return '\n'.join(report)


if __name__ == '__main__':
    report = generate_full_report()
    
    # 输出到文件
    output_file = CLAWX_DIR / 'WEEKS_IMPLEMENTATION_REPORT.md'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已生成：{output_file}")
    print("")
    print(report)
