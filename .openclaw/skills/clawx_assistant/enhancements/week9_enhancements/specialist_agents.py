"""
Week 9: 专业 Agent 子系统

提供三个角色化子 Agent：
- ExploreAgent: 信息探索与上下文收集
- PlanAgent: 任务分解与方案设计
- VerifyAgent: 结果校验与风险识别

这些 Agent 运行在主 Agent 的上下文中，复用其命令系统和记忆能力。
"""

from typing import Dict, List, Optional, Any
import re


class BaseSpecialistAgent:
    """专业 Agent 基类"""

    def __init__(self, main_agent, name: str):
        """
        Args:
            main_agent: 主 Agent 实例（EnhancedSuXiao 等）
            name: Agent 名称
        """
        self.main = main_agent
        self.name = name
        self._metadata: Dict[str, Any] = {}

    def execute(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行任务

        Args:
            task: 任务描述
            context: 额外上下文

        Returns:
            结果字典，至少包含 `result` 字段
        """
        raise NotImplementedError

    def _log(self, msg: str):
        """内部日志"""
        print(f"[{self.name}] {msg}")


class ExploreAgent(BaseSpecialistAgent):
    """探索 Agent：广度优先的信息收集"""

    def __init__(self, main_agent):
        super().__init__(main_agent, "ExploreAgent")
        self._metadata['role'] = 'exploration'

    def execute(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        self._log(f"开始探索: {task}")
        results = {
            'findings': [],
            'summary': '',
            'next_steps': []
        }

        # 1. 识别关键词/实体
        keywords = self._extract_keywords(task)
        self._log(f"提取关键词: {keywords}")

        # 2. 使用主 Agent 的命令系统进行探索
        for kw in keywords[:5]:
            try:
                # 调用搜索命令
                search_result = self.main.command_system.execute(
                    'search',
                    {'pattern': kw},
                    context or {}
                )
                results['findings'].append({
                    'keyword': kw,
                    'status': 'searched',
                    'result': search_result
                })
            except Exception as e:
                self._log(f"搜索失败 ({kw}): {e}")
                results['findings'].append({
                    'keyword': kw,
                    'status': 'error',
                    'error': str(e)
                })

        # 3. 生成总结
        results['summary'] = f"探索完成，搜索了 {len(results['findings'])} 个关键词"
        results['next_steps'] = ['planning']

        self._log("探索完成")
        return results

    def _extract_keywords(self, text: str) -> List[str]:
        """简单关键词提取（占位实现）"""
        # 去除停用词、标点，按空格分词
        words = re.findall(r'\\b[a-zA-Z]{3,}\\b', text.lower())
        # 去重
        return list(set(words))[:10]


class PlanAgent(BaseSpecialistAgent):
    """规划 Agent：结构化分解任务"""

    def __init__(self, main_agent):
        super().__init__(main_agent, "PlanAgent")
        self._metadata['role'] = 'planning'

    def execute(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        self._log(f"开始规划: {task}")

        plan = {
            'steps': [],
            'dependencies': {},
            'estimated_effort': 'unknown',
            'risks': []
        }

        # 1. 尝试复用主 Agent 的 planner
        if hasattr(self.main, 'planner') and self.main.planner:
            try:
                raw_plan = self.main.planner.create_plan(task, context or {})
                # 适配返回格式
                if isinstance(raw_plan, dict):
                    plan['steps'] = raw_plan.get('steps', [])
                    plan['dependencies'] = raw_plan.get('dependencies', {})
                    plan['estimated_effort'] = raw_plan.get('estimated_effort', 'from planner')
                    plan['risks'] = raw_plan.get('risks', [])
                else:
                    # 如果 planner 返回的是其他结构，先做简化处理
                    plan['steps'] = [{'id': i, 'description': s, 'type': 'from_planner'} for i, s in enumerate(str(raw_plan).split(';'))]
            except Exception as e:
                self._log(f"Planner 失败: {e}, 回退到本地分解")
                plan['steps'] = self._decompose_task(task)
        else:
            # 回退到本地简单分解
            plan['steps'] = self._decompose_task(task)

        self._log(f"分解为 {len(plan['steps'])} 个步骤")

        # 2. 依赖分析（简单线性依赖）
        # 确保 dependencies 是 dict
        if not isinstance(plan.get('dependencies'), dict):
            plan['dependencies'] = {}
        for i in range(1, len(plan['steps'])):
            plan['dependencies'][i] = [i-1]

        # 3. 风险评估（通用）
        plan['risks'] = self._identify_risks(task)

        # 4. 工作量预估
        plan['estimated_effort'] = f"{len(plan['steps'])} steps"

        self._log("规划完成")
        return plan

    def _decompose_task(self, task: str) -> List[Dict[str, str]]:
        """将任务分解为步骤（占位实现）"""
        # 这里应该是更智能的分解，目前仅按句号/分号分割
        parts = re.split(r'[.;；]', task)
        steps = []
        for i, part in enumerate(parts):
            part = part.strip()
            if part:
                steps.append({
                    'id': i,
                    'description': part,
                    'type': 'generic'
                })
        return steps if steps else [{'id': 0, 'description': task, 'type': 'single'}]

    def _identify_risks(self, task: str) -> List[str]:
        """识别通用风险"""
        risks = []
        if 'delete' in task.lower() or 'rm' in task.lower():
            risks.append('数据删除风险')
        if 'docker' in task.lower() or 'container' in task.lower():
            risks.append('容器操作风险')
        if 'git' in task.lower() and ('force' in task.lower() or 'reset' in task.lower()):
            risks.append('Git 历史改写风险')
        return risks


class VerifyAgent(BaseSpecialistAgent):
    """验证 Agent：结果核查"""

    def __init__(self, main_agent):
        super().__init__(main_agent, "VerifyAgent")
        self._metadata['role'] = 'verification'

    def execute(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        self._log(f"开始验证: {task}")

        verification = {
            'passed': True,
            'checks': [],
            'issues': [],
            'score': 1.0
        }

        # 1. 检查任务是否完成
        if context and context.get('completed'):
            verification['checks'].append('任务已完成 ✅')
        else:
            verification['checks'].append('任务状态未明确 ⚠️')
            verification['passed'] = False

        # 2. 检查是否有错误报告
        if context and context.get('error'):
            verification['issues'].append(f"执行错误: {context['error']}")
            verification['passed'] = False

        # 3. 尝试运行一个快速分析（如果有代码）
        # 如果 context 里有 'code' 或 'file' 字段，调用主 Agent 的 _analyze_code_command
        if context and ('code' in context or 'file' in context):
            try:
                # 优先使用主 Agent 已注册的分析命令处理方法
                if hasattr(self.main, '_analyze_code_command'):
                    analyze_result = self.main._analyze_code_command(
                        {'code': context.get('code', ''), 'file': context.get('file', '')},
                        context or {}
                    )
                elif hasattr(self.main, 'command_system') and 'analyze_code' in self.main.command_system.commands:
                    # 通过 command_system 调用
                    cmd_def = self.main.command_system.commands['analyze_code']
                    handler = cmd_def.get('handler') if isinstance(cmd_def, dict) else None
                    if handler:
                        analyze_result = handler(
                            {'code': context.get('code', ''), 'file': context.get('file', '')},
                            context or {}
                        )
                    else:
                        analyze_result = None
                else:
                    analyze_result = None

                verification['checks'].append('代码分析已完成')
                # 如果分析报告有严重问题，标记风险
                if analyze_result and isinstance(analyze_result, dict):
                    issues = analyze_result.get('issues', [])
                    if len(issues) > 2:
                        verification['issues'].append(f"发现 {len(issues)} 个代码问题")
                        verification['passed'] = False
            except Exception as e:
                self._log(f"分析命令失败: {e}")
                verification['issues'].append(f"验证命令执行失败: {e}")
                verification['passed'] = False

        # 4. 计算得分（简化）
        if not verification['issues']:
            verification['score'] = 1.0
        else:
            verification['score'] = max(0.0, 1.0 - 0.2 * len(verification['issues']))

        self._log(f"验证完成: {'通过' if verification['passed'] else '失败'}")
        return verification
