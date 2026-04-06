# -*- coding: utf-8 -*-
"""
ClawX Core - Performance Infrastructure: Skill Profiler (v2.0 - Week 21: 缓存统计)
Tracks execution time, success rates, cache performance, and resource usage for skills.

Week 21 Day 4 升级:
- 新增缓存命中率统计
- 按命令追踪 cache_hits/cache_misses/cache_hit_ratio
- 在 profiler_report 中展示缓存性能
"""

import time
import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime


class SkillProfiler:
    """数据驱动的技能执行性能分析器（含缓存统计）"""
    
    def __init__(self, log_path: str = None):
        self.log_path = log_path or os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'profiler_log.jsonl')
        self.metrics: Dict[str, Dict] = {}
        
        # Week 21 Day 4: 缓存统计
        self._cache_stats: Dict[str, Dict] = {}

    def start_session(self, skill_name: str, session_id: str) -> str:
        execution_id = f"{skill_name}_{session_id}_{int(time.time()*1000)}"
        self.metrics[execution_id] = {
            'skill_name': skill_name,
            'session_id': session_id,
            'start_time': time.time(),
            'status': 'in_progress'
        }
        return execution_id

    def end_session(self, execution_id: str, status: str = 'success', **kwargs):
        if execution_id not in self.metrics:
            return
        
        m = self.metrics[execution_id]
        m['end_time'] = time.time()
        m['duration'] = m['end_time'] - m['start_time']
        m['status'] = status
        
        # Week 21 Day 4: 提取并记录缓存信息
        if 'meta' in kwargs:
            meta = kwargs.get('meta', {})
            m['cache_hit'] = meta.get('cache_hit', False)
            m['cache_enabled'] = meta.get('cache_enabled', False)
        
        m.update(kwargs)
        
        # Week 21 Day 4: 更新缓存统计
        skill_name = m.get('skill_name')
        if skill_name:
            self._update_cache_stats(skill_name, m.get('cache_hit', False))
        
        self._log_to_file(m)
        del self.metrics[execution_id]

    def _update_cache_stats(self, command_name: str, cache_hit: bool):
        """
        更新缓存统计数据（Week 21 Day 4 新增）
        
        Args:
            command_name: 命令名称
            cache_hit: 是否命中缓存
        """
        if command_name not in self._cache_stats:
            self._cache_stats[command_name] = {
                'hits': 0,
                'misses': 0,
                'total': 0,
            }
        
        stats = self._cache_stats[command_name]
        stats['total'] += 1
        
        if cache_hit:
            stats['hits'] += 1
        else:
            stats['misses'] += 1

    def get_cache_stats(self) -> Dict:
        """
        获取缓存统计信息（Week 21 Day 4 新增）
        
        Returns:
            Dict: 缓存统计字典
              - total_commands: 总命令数
          - overall_hit_ratio: 总体命中率
          - commands: 各命令的详细统计
        """
        total_hits = sum(s['hits'] for s in self._cache_stats.values())
        total_misses = sum(s['misses'] for s in self._cache_stats.values())
        total = total_hits + total_misses
        
        commands_detail = {}
        for cmd_name, stats in self._cache_stats.items():
            hit_ratio = stats['hits'] / stats['total'] if stats['total'] > 0 else 0
            commands_detail[cmd_name] = {
                'hits': stats['hits'],
                'misses': stats['misses'],
                'total': stats['total'],
                'hit_ratio': round(hit_ratio * 100, 2),  # 百分比
            }
        
        return {
            'total_commands': len(self._cache_stats),
            'total_requests': total,
            'total_hits': total_hits,
            'total_misses': total_misses,
            'overall_hit_ratio': round(total_hits / total * 100, 2) if total > 0 else 0,
            'commands': dict(sorted(
                commands_detail.items(),
                key=lambda x: x[1]['total'],  # 按总调用次数排序
                reverse=True
            )),
        }

    def _log_to_file(self, data: Dict):
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        try:
            with open(self.log_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
        except Exception:
            pass

    def get_skill_stats(self, skill_name: str) -> Dict:
        """分析特定技能的历史数据"""
        all_stats = self.get_all_skill_stats()
        
        base_stats = all_stats.get(skill_name, {})
        
        # Week 21 Day 4: 合并缓存统计
        cache_stats = self._cache_stats.get(skill_name, {})
        if cache_stats:
            total = cache_stats['total']
            base_stats['cache_performance'] = {
                'hits': cache_stats['hits'],
                'misses': cache_stats['misses'],
                'hit_ratio': round(cache_stats['hits'] / total * 100, 2) if total > 0 else 0,
            }
        
        return base_stats

    def get_all_skill_stats(self) -> Dict[str, Dict]:
        """从 JSONL 日志聚合所有技能的统计"""
        if not os.path.exists(self.log_path):
            return {}
            
        skill_data = {}
        try:
            with open(self.log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    data = json.loads(line)
                    sname = data.get('skill_name')
                    if not sname: continue
                    
                    if sname not in skill_data:
                        skill_data[sname] = {'durations': [], 'success': 0, 'total': 0}
                    
                    entry = skill_data[sname]
                    entry['total'] += 1
                    if data.get('status') == 'success':
                        entry['success'] += 1
                    if 'duration' in data:
                        entry['durations'].append(data['duration'])
        except Exception:
            pass
            
        results = {}
        for sname, data in skill_data.items():
            durations = data['durations']
            results[sname] = {
                'avg_duration': round(sum(durations) / len(durations), 3) if durations else 0,
                'max_duration': round(max(durations), 3) if durations else 0,
                'min_duration': round(min(durations), 3) if durations else 0,
                'success_rate': round(data['success'] / data['total'] * 100, 2) if data['total'] > 0 else 0,
                'total_executions': data['total']
            }
        return results

    def generate_report(self) -> str:
        """
        生成完整的性能报告（Week 21 Day 4 升级版）
        
        包含：
        - 执行时间统计
        - 成功率
        - 缓存命中率（新增）
        """
        lines = []
        lines.append("=" * 60)
        lines.append("📊 ClawX Performance Report (Week 21 v2.0)")
        lines.append(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 60)
        
        # 基础技能统计
        all_stats = self.get_all_skill_stats()
        if all_stats:
            lines.append("\n📈 Execution Statistics:")
            lines.append("-" * 40)
            for sname, stats in sorted(all_stats.items(), 
                                       key=lambda x: x[1]['total_executions'], 
                                       reverse=True)[:10]:  # Top 10
                lines.append(f"  {sname}:")
                lines.append(f"    Executions: {stats['total_executions']}")
                lines.append(f"    Avg Duration: {stats['avg_duration']}s")
                lines.append(f"    Success Rate: {stats['success_rate']}%")
        
        # Week 21 Day 4: 缓存统计
        cache_stats = self.get_cache_stats()
        if cache_stats['total_commands'] > 0:
            lines.append("\n💾 Cache Performance (Week 21):")
            lines.append("-" * 40)
            lines.append(f"  Total Commands with Cache: {cache_stats['total_commands']}")
            lines.append(f"  Total Requests: {cache_stats['total_requests']}")
            lines.append(f"  Overall Hit Ratio: {cache_stats['overall_hit_ratio']}%")
            lines.append(f"\n  Top Cached Commands:")
            
            for cmd_name, cmd_cache in list(cache_stats['commands'].items())[:10]:
                bar = "█" * int(cmd_cache['hit_ratio'] / 5) + "░" * (20 - int(cmd_cache['hit_ratio'] / 5))
                lines.append(f"    {cmd_name}:")
                lines.append(f"      Hits: {cmd_cache['hits']} | Misses: {cmd_cache['misses']}")
                lines.append(f"      Hit Ratio: [{bar}] {cmd_cache['hit_ratio']}%")
        
        lines.append("\n" + "=" * 60)
        return "\n".join(lines)
