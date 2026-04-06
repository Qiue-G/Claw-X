"""---
name: skill_improver
version: "1.0.0"
description: 技能进化建议器（基于 usage data 生成优化建议）
author: ClawX Team
tags: ['improve', 'optimization', 'recommendation']
commands: ["skill_improve"]
---"""

"""
技能进化建议器 (MVP)

职责:
- 基于 UsageTracker 数据生成优化建议
- 识别高频慢命令（需要性能优化）
- 识别高错误率命令（需要改进健壮性）
- 提供命令使用报告和淘汰建议
- 生成可执行的改进任务

输出:
{
  "recommendations": [
    {
      "type": "slow_command",
      "command": "docker_logs",
      "avg_time_ms": 2540,
      "suggestion": "考虑添加日志缓存或增量拉取",
      "priority": "high"
    },
    ...
  ],
  "summary": "..."
}
"""

import sys
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any, Optional
import json

try:
    from .skill_usage_tracker import get_usage_tracker, SkillUsageTracker
    from .skill_registry import get_skill_registry
except ImportError:
    get_usage_tracker = None
    get_skill_registry = None


TZ = timezone(timedelta(hours=8))


class SkillImprover:
    """
    技能进化建议器
    
    不具有自动修改代码的能力（安全），只生成建议。
    建议可以导出为 markdown 报告或创建任务清单。
    """
    
    def __init__(self):
        self.tracker: Optional[SkillUsageTracker] = None
        self.registry = None
        
        if get_usage_tracker:
            self.tracker = get_usage_tracker()
        if get_skill_registry:
            self.registry = get_skill_registry()
        
        print("[SkillImprover] 已初始化")
    
    def analyze(self, 
                slow_threshold_ms: float = 1000.0,
                error_rate_threshold: float = 0.2,
                min_calls: int = 5,
                time_window_hours: Optional[int] = 24) -> Dict:
        """
        分析统计数据并提出建议（增强版）
        
        Args:
            slow_threshold_ms: 慢命令阈值（毫秒）
            error_rate_threshold: 错误率阈值（0-1）
            min_calls: 最小调用次数（低于此值忽略）
            time_window_hours: 时间窗口（小时），None=全部历史
            
        Returns:
            包含建议列表和分析总结的字典
        """
        if not self.tracker:
            return {'error': 'usage_tracker 未初始化'}
        
        data = self.tracker.data
        recommendations = []
        
        # 1. 慢命令检测（增强：考虑调用频率）
        for cmd, stats in data.items():
            if stats['total'] >= min_calls and stats['avg_time_ms'] >= slow_threshold_ms:
                # 计算性能影响分数 = 平均耗时 × 调用次数
                impact_score = stats['avg_time_ms'] * stats['total']
                
                if stats['avg_time_ms'] >= 5000:
                    priority = 'high'
                elif stats['avg_time_ms'] >= 2000:
                    priority = 'medium'
                else:
                    priority = 'low'
                
                # 高频慢命令提升优先级
                if stats['total'] >= 20 and stats['avg_time_ms'] >= 1000:
                    priority = 'high'
                
                recommendations.append({
                    'type': 'slow_command',
                    'command': cmd,
                    'avg_time_ms': round(stats['avg_time_ms'], 2),
                    'total_calls': stats['total'],
                    'impact_score': round(impact_score, 2),
                    'suggestion': self._suggest_for_slow_command(cmd, stats['avg_time_ms'], stats['total']),
                    'priority': priority
                })
        
        # 2. 高错误率命令检测（增强：考虑错误模式）
        for cmd, stats in data.items():
            if stats['total'] >= min_calls:
                fail_rate = stats['fail'] / stats['total']
                if fail_rate >= error_rate_threshold:
                    # 根据错误率和调用次数确定优先级
                    if fail_rate >= 0.5:
                        priority = 'critical'
                    elif fail_rate >= 0.3 or (fail_rate >= 0.2 and stats['total'] >= 10):
                        priority = 'high'
                    else:
                        priority = 'medium'
                    
                    recommendations.append({
                        'type': 'high_error_rate',
                        'command': cmd,
                        'fail_rate': round(fail_rate * 100, 1),
                        'total_calls': stats['total'],
                        'fail_count': stats['fail'],
                        'suggestion': self._suggest_for_error_prone_command(cmd, fail_rate, stats['total']),
                        'priority': priority
                    })
        
        # 3. 低频命令检查（增强：考虑技能重要性）
        if self.registry:
            all_skills = self.registry.list_skills()
            for skill in all_skills:
                for cmd in skill.commands:
                    cmd_data = data.get(cmd, {})
                    total = cmd_data.get('total', 0)
                    
                    # 核心技能的低频命令更值得关注
                    is_core = any(keyword in cmd.lower() for keyword in ['git', 'bash', 'search', 'memory'])
                    
                    if total < 3:
                        priority = 'medium' if is_core else 'low'
                        recommendations.append({
                            'type': 'low_usage',
                            'command': cmd,
                            'total_calls': total,
                            'is_core_skill': is_core,
                            'suggestion': '考虑移除、标记为 experimental，或加强文档和示例' if not is_core else '核心功能使用率低，建议检查是否难以发现或使用',
                            'priority': priority
                        })
        
        # 4. 新增：趋势分析（最近使用 vs 历史平均）
        recommendations.extend(self._analyze_trends(data))
        
        # 5. 新增：命令依赖分析
        recommendations.extend(self._analyze_command_patterns(data))
        
        # 生成总结
        summary = self._generate_summary(recommendations)
        
        return {
            'generated_at': datetime.now(TZ).isoformat(),
            'total_analyzed': len(data),
            'recommendations': sorted(recommendations, 
                                     key=lambda x: {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}[x['priority']]),
            'summary': summary
        }
    
    def _suggest_for_slow_command(self, command: str, avg_ms: float, total_calls: int) -> str:
        """为慢命令提供建议（增强版 - 更精准）"""
        suggestions = []
        
        # 严重程度判断
        if avg_ms >= 10000:
            suggestions.append("⚠️ 严重性能问题！建议立即优化")
        elif avg_ms >= 5000:
            suggestions.append("性能瓶颈 detected")
        
        # 基于命令类型的精准建议
        if 'docker' in command or 'k8s' in command or 'container' in command:
            suggestions.append("容器操作优化：1) 添加连接池复用连接 2) 批量查询减少 round-trip 3) 使用事件驱动替代轮询 4) 本地缓存容器状态")
        elif 'git' in command:
            suggestions.append("Git 操作优化：1) 使用浅克隆 (--depth=1) 2) 限制日志条數 3) 添加结果缓存 (--cache) 4) 并行执行独立操作")
        elif 'search' in command or 'find' in command or 'grep' in command:
            suggestions.append("搜索操作优化：1) 添加文件类型过滤 2) 排除无关目录 (.git, node_modules) 3) 使用增量搜索 4) 考虑使用 ag/rg 替代 grep")
        elif 'memory' in command or 'db' in command or 'cache' in command:
            suggestions.append("数据访问优化：1) 优化查询语句（添加索引/限制字段）2) 添加 LRU 缓存层 3) 使用连接池 4) 批量操作减少 IO")
        elif 'bash' in command or 'shell' in command or 'execute' in command:
            suggestions.append("外部命令优化：1) 异步执行 + 回调 2) 添加超时控制 3) 批量处理减少进程启动开销 4) 使用管道组合命令")
        elif 'http' in command or 'web' in command or 'fetch' in command or 'request' in command:
            suggestions.append("网络请求优化：1) 启用连接池 (keep-alive) 2) 添加重试 + 指数退避 3) 启用压缩 4) 使用异步 IO (aiohttp)")
        elif 'file' in command or 'read' in command or 'write' in command:
            suggestions.append("文件 IO 优化：1) 使用缓冲 IO 2) 批量读写 3) 异步文件操作 4) 内存映射大文件")
        elif 'parse' in command or 'extract' in command or 'process' in command:
            suggestions.append("数据处理优化：1) 使用生成器处理大数据 2) 并行处理 (multiprocessing) 3) 流式处理避免全量加载 4) 使用更高效解析库")
        else:
            suggestions.append("通用优化：1) 添加缓存机制 2) 减少不必要的数据加载 3) 优化算法复杂度 4) 使用更高效的数据结构")
        
        # 基于调用频率的优先级建议
        if total_calls >= 100:
            suggestions.append(f"🔥 超高频命令（{total_calls} 次），优化收益最大，建议优先处理")
        elif total_calls >= 50:
            suggestions.append(f"高频命令（{total_calls} 次），建议优先优化")
        elif total_calls >= 20:
            suggestions.append("中频命令，建议添加性能监控和缓存")
        
        # 基于耗时的具体优化
        if avg_ms >= 5000:
            suggestions.append("严重超时：1) 添加进度指示器 2) 支持后台执行 3) 提供超时参数 4) 考虑结果分页")
        elif avg_ms >= 2000:
            suggestions.append("性能较差：1) 添加超时控制 2) 优化关键路径 3) 考虑异步执行选项")
        
        if not suggestions:
            suggestions.append("可考虑：1) 添加缓存机制 2) 减少不必要的数据加载 3) 优化关键路径")
        
        return "；".join(suggestions)
    
    def _suggest_for_error_prone_command(self, command: str, fail_rate: float, total_calls: int) -> str:
        """为高错误率命令提供建议（增强版 - 更精准）"""
        suggestions = []
        
        # 严重程度
        if fail_rate >= 0.5:
            suggestions.append("🚨 错误率极高！需要立即修复或暂时禁用")
        elif fail_rate >= 0.3:
            suggestions.append("错误率较高，建议优先处理")
        elif fail_rate >= 0.2:
            suggestions.append("错误率偏高，建议改进健壮性")
        
        # 基于错误模式的精准建议
        if 'file' in command or 'path' in command or 'read' in command or 'write' in command:
            suggestions.append("文件操作易错：1) 添加路径存在性验证 2) 检查文件权限 3) 处理文件不存在/被占用 4) 使用 try-except-finally 确保资源释放")
        elif 'git' in command:
            suggestions.append("Git 操作易错：1) 检查仓库状态 (is_git_repo) 2) 处理冲突和未提交更改 3) 验证分支/标签存在性 4) 设置合理的超时")
        elif 'network' in command or 'http' in command or 'fetch' in command or 'request' in command:
            suggestions.append("网络操作易错：1) 添加重试机制（指数退避）2) 处理超时和连接失败 3) 检查 HTTP 状态码 4) 处理 DNS 解析失败")
        elif 'memory' in command or 'cache' in command or 'db' in command:
            suggestions.append("数据访问易错：1) 处理键/记录不存在 2) 添加连接超时和重试 3) 处理并发冲突 4) 检查容量限制和过期策略")
        elif 'parse' in command or 'extract' in command or 'validate' in command:
            suggestions.append("解析验证易错：1) 添加输入格式预检查 2) 处理边界情况（空值/异常格式）3) 提供详细错误位置信息 4) 使用更宽松的解析模式")
        elif 'docker' in command or 'container' in command or 'k8s' in command:
            suggestions.append("容器操作易错：1) 检查容器/服务状态 2) 处理镜像不存在 3) 验证网络和端口配置 4) 处理权限和资源限制")
        elif 'bash' in command or 'shell' in command or 'execute' in command:
            suggestions.append("外部命令易错：1) 验证命令存在性 2) 处理非零退出码 3) 捕获 stderr 输出 4) 设置超时防止挂起")
        elif 'search' in command or 'find' in command or 'query' in command:
            suggestions.append("搜索查询易错：1) 处理无结果情况 2) 验证查询语法 3) 限制结果数量 4) 处理特殊字符和转义")
        else:
            suggestions.append("通用建议：1) 完善异常处理 2) 添加输入验证 3) 提供友好的错误信息 4) 记录详细日志便于调试")
        
        # 基于调用频率的影响评估
        if total_calls >= 50:
            suggestions.append(f"🔥 高频命令（{total_calls} 次）且错误率 {round(fail_rate*100, 1)}%，影响范围广，需立即修复")
        elif total_calls >= 20:
            suggestions.append(f"中频命令（{total_calls} 次），建议添加完善的异常处理和用户提示")
        elif total_calls >= 10:
            suggestions.append("调用次数较多，影响用户体验，建议改进错误处理")
        
        # 基于错误率的额外建议
        if fail_rate >= 0.3:
            suggestions.append("高错误率可能需要：1) 重新设计 API 2) 添加前置条件检查 3) 提供降级方案 4) 考虑标记为不稳定")
        
        if not suggestions:
            suggestions.append("建议：1) 检查异常处理 2) 添加输入验证 3) 提供友好错误提示 4) 记录详细日志")
        
        return "；".join(suggestions)
    
    def _analyze_trends(self, data: Dict) -> List[Dict]:
        """
        分析使用趋势（增强版）
        
        检测最近使用频率变化，识别：
        - 新兴热门命令（使用频率上升）
        - 衰退命令（使用频率下降）
        - 周期性命令（定期使用）
        """
        recommendations = []
        now = datetime.now(TZ)
        recent_hour = now - timedelta(hours=1)
        recent_day = now - timedelta(days=1)
        recent_week = now - timedelta(days=7)
        
        for cmd, stats in data.items():
            if 'history' not in stats or not stats['history']:
                continue
            
            # 分析历史数据的时间分布
            history = stats['history']
            recent_hour_count = 0
            recent_day_count = 0
            recent_week_count = 0
            
            for record in history[-100:]:  # 分析最近 100 条记录
                try:
                    ts_str = record.get('ts', '')
                    if ts_str:
                        ts = datetime.fromisoformat(ts_str)
                        if ts >= recent_hour:
                            recent_hour_count += 1
                        if ts >= recent_day:
                            recent_day_count += 1
                        if ts >= recent_week:
                            recent_week_count += 1
                except:
                    pass
            
            total = stats['total']
            avg_time_ms = stats['avg_time_ms']
            
            # 1. 新兴热门命令：最近 1 小时使用频率 > 历史平均的 2 倍
            if total > 5 and recent_hour_count >= 3:
                # 计算历史平均每小时调用次数
                first_used = None
                for record in history:
                    if 'ts' in record:
                        try:
                            first_used = datetime.fromisoformat(record['ts'])
                            break
                        except:
                            pass
                
                if first_used:
                    time_span_hours = max(1, (now - first_used).total_seconds() / 3600)
                    historical_avg_per_hour = total / time_span_hours
                    
                    if recent_hour_count > historical_avg_per_hour * 1.5:  # 降低阈值到 1.5 倍
                        recommendations.append({
                            'type': 'trending_up',
                            'command': cmd,
                            'recent_hour_calls': recent_hour_count,
                            'total_calls': total,
                            'growth_rate': round(recent_hour_count / max(0.1, historical_avg_per_hour), 2),
                            'suggestion': f'使用频率显著上升（{recent_hour_count} 次/小时），建议：1) 确保性能足够 2) 添加监控 3) 考虑缓存',
                            'priority': 'medium' if avg_time_ms < 500 else 'high'
                        })
            
            # 2. 高频但性能下降：最近调用平均耗时 > 历史平均的 1.5 倍
            if recent_day_count >= 5:
                recent_times = []
                for record in history[-50:]:
                    if 'time_ms' in record:
                        recent_times.append(record['time_ms'])
                
                if recent_times:
                    recent_avg = sum(recent_times[-10:]) / min(10, len(recent_times[-10:]))
                    if recent_avg > avg_time_ms * 1.2 and recent_avg > 1000:  # 降低阈值到 1.2 倍
                        recommendations.append({
                            'type': 'performance_degradation',
                            'command': cmd,
                            'recent_avg_ms': round(recent_avg, 2),
                            'historical_avg_ms': round(avg_time_ms, 2),
                            'degradation_rate': round(recent_avg / max(1, avg_time_ms), 2),
                            'suggestion': f'性能下降警告！最近平均耗时 {round(recent_avg, 0)}ms vs 历史 {round(avg_time_ms, 0)}ms，建议：1) 检查外部依赖 2) 清理缓存 3) 优化查询',
                            'priority': 'high'
                        })
            
            # 3. 周期性命令：每周使用但总次数不多
            if recent_week_count >= 2 and recent_day_count <= 2 and total < 20:  # 降低阈值
                recommendations.append({
                    'type': 'periodic_command',
                    'command': cmd,
                    'weekly_calls': recent_week_count,
                    'total_calls': total,
                    'suggestion': '周期性使用命令，建议：1) 确保文档清晰 2) 添加使用示例 3) 考虑自动化',
                    'priority': 'low'
                })
        
        return recommendations
    
    def _analyze_command_patterns(self, data: Dict) -> List[Dict]:
        """
        分析命令使用模式（增强版）
        
        识别：
        - 命令组合模式（经常一起使用的命令）
        - 孤立命令（很少与其他命令配合）
        - 命令依赖关系
        - 使用场景聚类
        """
        recommendations = []
        
        if len(data) < 3:
            return recommendations
        
        # 1. 识别核心命令（高频）和边缘命令（低频）
        sorted_cmds = sorted(data.items(), key=lambda x: x[1]['total'], reverse=True)
        total_commands = len(sorted_cmds)
        
        # 前 20% 是核心命令，后 30% 是边缘命令
        core_count = max(1, int(total_commands * 0.2))
        edge_count = max(1, int(total_commands * 0.3))
        
        core_commands = sorted_cmds[:core_count]
        edge_commands = sorted_cmds[-edge_count:]
        
        # 2. 分析命令前缀模式（识别命令族）
        prefix_groups = {}
        for cmd, stats in data.items():
            # 提取命令前缀（第一个下划线前的部分）
            parts = cmd.split('_')
            prefix = parts[0] if len(parts) > 1 else cmd
            if prefix not in prefix_groups:
                prefix_groups[prefix] = []
            prefix_groups[prefix].append((cmd, stats['total']))
        
        # 识别不平衡的命令族
        for prefix, cmds in prefix_groups.items():
            if len(cmds) >= 2:
                totals = [t for _, t in cmds]
                avg_usage = sum(totals) / len(totals)
                max_usage = max(totals)
                min_usage = min(totals)
                
                # 如果族内使用差异很大（降低阈值）
                if max_usage > avg_usage * 2 and min_usage < avg_usage * 0.5:  # 降低阈值
                    recommendations.append({
                        'type': 'unbalanced_command_family',
                        'command_family': prefix,
                        'commands': [c[0] for c in cmds],
                        'max_usage': max_usage,
                        'min_usage': min_usage,
                        'suggestion': f'{prefix} 命令族使用不均衡，建议：1) 推广低频命令 2) 检查是否设计不合理 3) 提供组合使用示例',
                        'priority': 'low'
                    })
        
        # 3. 识别孤立命令（低频且可能是唯一前缀）
        for cmd, stats in edge_commands:
            if stats['total'] < 3:
                parts = cmd.split('_')
                prefix = parts[0] if len(parts) > 1 else cmd
                
                # 如果该前缀只有一个命令且使用频率低
                if len(prefix_groups.get(prefix, [])) == 1:
                    recommendations.append({
                        'type': 'isolated_command',
                        'command': cmd,
                        'total_calls': stats['total'],
                        'is_unique_prefix': True,
                        'suggestion': '孤立命令（唯一前缀且低频），建议：1) 评估是否存在必要 2) 考虑合并到相关命令 3) 提供使用场景文档',
                        'priority': 'low'
                    })
                else:
                    recommendations.append({
                        'type': 'isolated_command',
                        'command': cmd,
                        'total_calls': stats['total'],
                        'is_unique_prefix': False,
                        'suggestion': '使用频率低，建议：1) 检查功能是否过时 2) 加强文档和示例 3) 考虑标记为 experimental',
                        'priority': 'low'
                    })
        
        # 4. 识别潜在命令组合（基于命名模式）
        # 例如：memory_search 和 memory_cleanup 可能经常一起使用
        potential_combinations = []
        for prefix, cmds in prefix_groups.items():
            if len(cmds) >= 2:
                # 同一前缀的命令可能形成工作流
                cmd_names = [c[0] for c in cmds]
                potential_combinations.append({
                    'prefix': prefix,
                    'commands': cmd_names,
                    'suggestion': f'建议为 {prefix}* 命令创建组合使用示例或快捷工作流'
                })
        
        # 5. 识别性能敏感命令（高频 + 中等耗时）
        for cmd, stats in data.items():
            if stats['total'] >= 10 and 500 <= stats['avg_time_ms'] <= 2000:
                # 高频但性能中等，优化空间大
                impact_score = stats['total'] * stats['avg_time_ms']
                if impact_score > 10000:  # 总影响分数高
                    recommendations.append({
                        'type': 'optimization_candidate',
                        'command': cmd,
                        'total_calls': stats['total'],
                        'avg_time_ms': round(stats['avg_time_ms'], 2),
                        'impact_score': round(impact_score, 2),
                        'suggestion': f'高影响力优化目标（影响分数 {round(impact_score, 0)}），建议优先优化，收益显著',
                        'priority': 'medium'
                    })
        
        return recommendations
    
    def _generate_summary(self, recommendations: List[Dict]) -> str:
        """生成分析总结（增强版）"""
        counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        types = {}
        total_impact_score = 0
        
        for rec in recommendations:
            counts[rec['priority']] += 1
            t = rec['type']
            types[t] = types.get(t, 2) + 1
            
            # 计算总影响分数
            if 'impact_score' in rec:
                total_impact_score += rec['impact_score']
        
        # 计算健康度评分（100 分制）
        total_cmds = self.tracker.data.__len__() if self.tracker else 0
        penalty = counts['critical'] * 20 + counts['high'] * 10 + counts['medium'] * 5 + counts['low'] * 2
        health_score = max(0, 100 - penalty)
        
        summary_lines = [
            f"🔍 技能健康度分析报告",
            f"📊 扫描命令数：{total_cmds}",
            f"💯 健康度评分：{health_score}/100",
            f"⚠️  发现 {len(recommendations)} 项建议:"
        ]
        
        # 按优先级显示
        for priority in ['critical', 'high', 'medium', 'low']:
            if counts[priority] > 0:
                emoji = {'critical': '🚨', 'high': '⚠️', 'medium': '⚡', 'low': '💡'}[priority]
                summary_lines.append(f"  {emoji} {priority.upper()}: {counts[priority]} 项")
        
        # 显示主要问题类型
        if types:
            summary_lines.append("📋 建议类型分布:")
            sorted_types = sorted(types.items(), key=lambda x: x[1], reverse=True)[:5]
            for t, c in sorted_types:
                type_emoji = {
                    'slow_command': '🐌',
                    'high_error_rate': '❌',
                    'low_usage': '📉',
                    'trending_up': '📈',
                    'performance_degradation': '⬇️',
                    'isolated_command': '🔍',
                    'optimization_candidate': '⚡',
                    'unbalanced_command_family': '⚖️'
                }.get(t, '📌')
                summary_lines.append(f"  {type_emoji} {t}: {c} 项")
        
        # 如果有高影响分数，显示
        if total_impact_score > 0:
            summary_lines.append(f"🎯 总性能影响分数：{round(total_impact_score, 0)}")
        
        # 行动建议
        if counts['critical'] > 0:
            summary_lines.append("💡 建议下一步：立即处理 CRITICAL 级别问题！")
        elif counts['high'] > 0:
            summary_lines.append("💡 建议下一步：优先处理 HIGH 级别问题，制定优化计划")
        elif len(recommendations) > 0:
            summary_lines.append("💡 建议下一步：查看详细报告，逐步优化")
        else:
            summary_lines.append("💡 建议下一步：保持当前状态，定期监控")
        
        return "\n".join(summary_lines)
    
    def export_markdown_report(self, filepath: Path) -> bool:
        """
        导出分析报告为 Markdown 格式
        
        Args:
            filepath: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            analysis = self.analyze()
            
            lines = [
                f"# ClawX 技能进化报告",
                f"生成时间: {analysis['generated_at']}",
                "",
                "## 总结",
                analysis['summary'],
                "",
                "## 详细建议",
                ""
            ]
            
            if not analysis['recommendations']:
                lines.append("✅ 没有发现需要改进的问题！")
            else:
                for i, rec in enumerate(analysis['recommendations'], 1):
                    # 获取命令名（某些类型使用不同的字段）
                    cmd_name = rec.get('command', rec.get('command_family', 'unknown'))
                    
                    lines.extend([
                        f"### {i}. [{rec['priority'].upper()}] {rec['type']} - `{cmd_name}`",
                        f"- 建议：{rec['suggestion']}"
                    ])
                    if 'avg_time_ms' in rec:
                        lines.append(f"- 平均耗时：{rec['avg_time_ms']} ms")
                    if 'fail_rate' in rec:
                        lines.append(f"- 失败率：{rec['fail_rate']}%")
                    if 'total_calls' in rec:
                        lines.append(f"- 总调用次数：{rec['total_calls']}")
                    if 'recent_hour_calls' in rec:
                        lines.append(f"- 最近 1 小时调用：{rec['recent_hour_calls']}")
                    if 'growth_rate' in rec:
                        lines.append(f"- 增长率：{rec['growth_rate']}x")
                    if 'recent_avg_ms' in rec:
                        lines.append(f"- 最近平均耗时：{rec['recent_avg_ms']} ms")
                    if 'degradation_rate' in rec:
                        lines.append(f"- 性能下降比率：{rec['degradation_rate']}x")
                    lines.append("")
            
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
            
            print(f"[SkillImprover] 报告已导出: {filepath}")
            return True
        except Exception as e:
            print(f"[SkillImprover] 导出失败: {e}")
            return False


# 全局单例
_global_improver: Optional[SkillImprover] = None

def get_skill_improver() -> Optional[SkillImprover]:
    """获取全局 SkillImprover 实例"""
    global _global_improver
    if _global_improver is None:
        _global_improver = SkillImprover()
    return _global_improver


# 快速分析函数
def quick_analysis() -> Dict:
    """快速分析（单个函数调用）"""
    imp = get_skill_improver()
    if imp:
        return imp.analyze()
    return {'error': 'SkillImprover 未初始化'}
