# -*- coding: utf-8 -*-
"""
ClawX Core - L5: Query Engine
The "Brain" that orchestrates query analysis, tool selection, and result synthesis.
"""

import os
import time
import json
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from .profiler import SkillProfiler


class IntentClassifier:
    """Classifies user queries into distinct technical or creative intents."""
    def analyze(self, query: str) -> Dict[str, Any]:
        technical_keywords = ['code', 'programming', 'bug', 'error', 'performance', 'optimize', 'debug', 'analysis', 'system', 'algorithm', 'function', 'variable', 'class', 'method', '代码', '编程', '性能', '优化', '调试', '分析', '系统', '算法', '函数', '变量', '类', '方法']
        creative_keywords = ['design', 'creative', 'ui', 'ux', 'experience', 'product', 'solution', 'color', 'layout', 'interaction', '设计', '创意', '界面', '体验', '构思', '产品', '方案', '色彩', '布局', '交互']
        learning_keywords = ['learn', 'tutorial', 'how', 'help', 'guide', 'teach', 'explain', 'principle', '学习', '教程', '怎么', '如何', '帮助', '指导', '教学', '解释', '原理']
        system_keywords = ['status', 'evolution', 'report', 'stats', 'settings', '状态', '进化', '报告', '统计', '设置']
        
        query_lower = query.lower()
        confidence = 0.7
        
        for k in technical_keywords:
            if k in query_lower: return {'intent': 'technical', 'confidence': 0.9}
        for k in creative_keywords:
            if k in query_lower: return {'intent': 'creative', 'confidence': 0.9}
        for k in learning_keywords:
            if k in query_lower: return {'intent': 'learning', 'confidence': 0.8}
        for k in system_keywords:
            if k in query_lower: return {'intent': 'system', 'confidence': 0.85}
            
        return {'intent': 'general', 'confidence': confidence}

class ToolSelector:
    """Intelligent selection of tools based on intent and performance history."""
    def __init__(self, profiler: Optional[SkillProfiler] = None):
        self.profiler = profiler

    def select_tools(self, intent_analysis: Dict, session_history: List[Dict]) -> List[Dict]:
        intent = intent_analysis['intent']
        
        # Candidate mapping
        candidates = {
            'technical': ['git_status_handler', 'bash_command_handler', 'debug_enhanced', 'code_review'],
            'creative': ['design_generator', 'creative_brainstorm', 'ux_analyzer'],
            'learning': ['knowledge_base', 'explain_concept'],
            'system': ['system_monitor', 'profiler_report']
        }
        
        selected_names = candidates.get(intent, [])
        
        # Smart Filtering based on Performance (Phase 2)
        if self.profiler and selected_names:
            stats = self.profiler.get_all_skill_stats()
            # If a tool has < 50% success rate or is excessively slow (> 10s), deprioritize it
            final_tools = []
            for name in selected_names:
                s_stat = stats.get(name, {})
                if s_stat.get('success_rate', 1.0) < 0.5:
                    continue # Skip very unstable tools
                final_tools.append({'name': name, 'parameters': {}})
            return final_tools
            
        return [{'name': n, 'parameters': {}} for n in selected_names]

class ResultSynthesizer:
    """Synthesizes tool outputs into a cohesive final response."""
    
    def synthesize(self, results: List[Dict], intent_analysis: Dict, evolution_level: int = 1) -> str:
        """Legacy method: returns plain text (for backward compatibility)."""
        if not results:
            return "No tool output generated."
        
        final_output = []
        for r in results:
            if r.get('result'):
                res = r['result']
                if isinstance(res, dict):
                    content = res.get('result') or res.get('output') or str(res)
                else:
                    content = str(res)
                final_output.append(content)
            elif r.get('errors'):
                final_output.append(f"Error: {', '.join(r['errors'])}")
        
        return "\n\n".join(final_output)


class QueryEngine:
    """The main L5 orchestrator."""
    def __init__(self, profiler: Optional[SkillProfiler] = None):
        self.profiler = profiler or SkillProfiler()
        self.classifier = IntentClassifier()
        self.selector = ToolSelector(profiler=self.profiler)
        self.synthesizer = ResultSynthesizer()

    def process_query(self, query: str, session_id: str, context: List[Dict], aggregator: Any) -> str:
        """
        The core execution loop for a query.
        
        Args:
            query: User query string
            session_id: Session identifier
            context: Context dictionary
            aggregator: CommandAggregator instance
            
        Returns:
            str: Plain text response
        """
        # 1. Analyze Intent
        intent_analysis = self.classifier.analyze(query)
        
        # 2. Select Tools
        tools_to_run = self.selector.select_tools(intent_analysis, context)
        
        # 3. Execute Tools via Aggregator
        results = []
        for tool in tools_to_run:
            tname = tool['name']
            exec_id = self.profiler.start_session(tname, session_id)
            
            try:
                res = aggregator.execute(tname, query=query, context=context)
                results.append(res)
                self.profiler.end_session(exec_id, status='success', result_count=1)
            except Exception as e:
                self.profiler.end_session(exec_id, status='error', error=str(e))
                results.append({'errors': [str(e)]})
        
        # 4. Get evolution level
        level = aggregator.config.get('evolution_level', 1)
        
        # 5. Synthesize Result (plain text)
        return self.synthesizer.synthesize(results, intent_analysis, level)
