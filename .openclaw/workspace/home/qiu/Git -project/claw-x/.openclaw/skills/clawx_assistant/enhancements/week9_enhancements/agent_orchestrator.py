"""
Week 9: Agent Orchestrator

负责在 Agent 主循环中根据任务类型路由到合适的专业子 Agent。
支持单 Agent 调用和多 Agent 串联。
"""

from typing import Dict, List, Optional, Any, Callable
import re


class AgentOrchestrator:
    """
    主 Agent 的调度器

    使用方法:
        orchestrator = AgentOrchestrator(main_agent)
        orchestrator.register_agent('explore', explore_agent)
        orchestrator.register_agent('plan', plan_agent)
        orchestrator.register_agent('verify', verify_agent)

        # 执行任务
        result = orchestrator.execute(task, context)
    """

    def __init__(self, main_agent):
        """
        Args:
            main_agent: 主 Agent 实例（作为 Fallback 和命令执行者）
        """
        self.main = main_agent
        self.agents: Dict[str, Any] = {}
        self._setup_default_routes()

    def register_agent(self, name: str, agent_instance):
        """注册子 Agent"""
        self.agents[name] = agent_instance
        print(f"[Orchestrator] 已注册 Agent: {name}")

    def execute(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行任务，自动路由到合适的 Agent。

        Args:
            task: 用户任务描述
            context: 任务上下文（可选）

        Returns:
            执行结果字典
        """
        # 1. 识别任务类型
        route = self._route(task)
        agent_name = route['agent']
        mode = route.get('mode', 'single')

        self.main._log(f"路由: {task[:50]}... -> {agent_name} (mode={mode})")

        # 2. 执行
        if mode == 'pipeline' and agent_name == 'plan+explore+verify':
            return self._execute_pipeline(task, context)
        elif agent_name in self.agents:
            agent = self.agents[agent_name]
            return agent.execute(task, context)
        else:
            # Fallback 到主 Agent
            self.main._log(f"未找到匹配 Agent: {agent_name}, 使用主 Agent")
            return {
                'result': self.main.handle(task),
                'agent': 'main',
                'status': 'completed'
            }

    def _route(self, task: str) -> Dict[str, Any]:
        """
        路由规则匹配（复杂任务优先）

        返回示例: {'agent': 'explore', 'confidence': 0.8}
        """
        task_lower = task.lower()

        # 1. 复杂任务：端到端流程 (最高优先级)
        if self._match_complex(task_lower):
            return {'agent': 'plan+explore+verify', 'mode': 'pipeline', 'confidence': 0.85}

        # 2. 规划型任务
        if self._match_planning(task_lower):
            return {'agent': 'plan', 'confidence': 0.9}

        # 3. 验证型任务
        if self._match_verification(task_lower):
            return {'agent': 'verify', 'confidence': 0.9}

        # 4. 探索型任务
        if self._match_exploration(task_lower):
            return {'agent': 'explore', 'confidence': 0.8}

        # 5. 默认 fallback
        return {'agent': 'main', 'confidence': 0.5}

    def _execute_pipeline(self, task: str, context: Optional[Dict]) -> Dict[str, Any]:
        """串联执行：Plan -> Explore -> Verify"""
        results = {
            'pipeline': True,
            'stages': [],
            'final_result': None
        }

        # Stage 1: Plan
        if 'plan' in self.agents:
            plan_result = self.agents['plan'].execute(task, context)
            results['stages'].append({'stage': 'plan', 'result': plan_result})
            # 更新 context，让后续阶段看到计划
            if context is None:
                context = {}
            context['plan'] = plan_result

        # Stage 2: Explore (基于 plan 细化)
        if 'explore' in self.agents:
            explore_task = f"为以下任务收集信息: {task}"
            explore_result = self.agents['explore'].execute(explore_task, context)
            results['stages'].append({'stage': 'explore', 'result': explore_result})
            context['exploration'] = explore_result

        # Stage 3: Verify (检查前面结果)
        if 'verify' in self.agents:
            verify_result = self.agents['verify'].execute(
                f"验证上述任务是否完成",
                context
            )
            results['stages'].append({'stage': 'verify', 'result': verify_result})
            results['final_result'] = verify_result
        else:
            results['final_result'] = results['stages'][-1]['result'] if results['stages'] else None

        results['status'] = 'completed'
        return results

    def _setup_default_routes(self):
        """默认路由规则"""
        self.routes = [
            # 规划类
            {'pattern': r'如何实现|设计.*方案|分解任务|步骤|计划|规划|架构设计', 'agent': 'plan'},
            {'pattern': r'重构|优化架构|拆解|结构设计', 'agent': 'plan'},

            # 探索类
            {'pattern': r'搜索|查找|有哪些|哪里|探索|发现|资料|信息|上下文|相关文件|依赖|代码库', 'agent': 'explore'},
            {'pattern': r'列表|目录|看一下|显示', 'agent': 'explore'},

            # 验证类
            {'pattern': r'验证|检查|测试|review|风险|安全性|审计|确认', 'agent': 'verify'},

            # 复杂类：端到端任务
            {'pattern': r'从头(实现|开始)|完整流程|端到端|全流程|实现.*从零|完整实现', 'agent': 'plan+explore+verify'},
        ]

    def _match_planning(self, text: str) -> bool:
        return any(re.search(p['pattern'], text) for p in self.routes if p['agent'] == 'plan')

    def _match_exploration(self, text: str) -> bool:
        return any(re.search(p['pattern'], text) for p in self.routes if p['agent'] == 'explore')

    def _match_verification(self, text: str) -> bool:
        return any(re.search(p['pattern'], text) for p in self.routes if p['agent'] == 'verify')

    def _match_complex(self, text: str) -> bool:
        return any(re.search(p['pattern'], text) for p in self.routes if p['agent'] == 'plan+explore+verify')


def setup_orchestrator(main_agent):
    """
    快速设置 Orchestrator 并注册标准 Agent

    Args:
        main_agent: 主 Agent 实例

    Returns:
        AgentOrchestrator 实例
    """
    orchestrator = AgentOrchestrator(main_agent)

    # 这里会导入并注册 Week 9 的专业 Agent
    # 为了避免循环导入，延迟到 patch 中实现

    return orchestrator
