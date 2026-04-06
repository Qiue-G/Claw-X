"""---
name: system_test_engine
version: "1.0.0"
description: 系统级测试引擎（工作流、套件、环境隔离）
author: ClawX Team
tags: ['system', 'testing', 'framework']
commands: ["skill_suite", "skill_workflow"]
depends:
  - skill: skill_tester
    version: ">=1.0.0"
    required: true
---"""

"""
system_test_engine - 系统级测试能力

扩展点:
- 测试套件（ suites ）：分组管理测试用例
- 工作流测试（ workflow ）：多技能串联 + 中间状态验证
- 环境隔离（ isolation ）：每个测试独立 context + temp dir
- 断言增强（ fluent assertions ）

用法:
  /skill_suite --list
  /skill_suite --run full_integration
  /skill_workflow tests/workflows/deploy_pipeline.yaml
"""

import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

# 引入基础测试器（避免循环导入）
def _get_tester():
    from enhancements.week16_skills.skill_tester import get_tester
    return get_tester()


@dataclass
class TestStep:
    """工作流步骤"""
    skill: str
    args: Dict[str, Any] = field(default_factory=dict)
    assert_: Dict[str, Any] = field(default_factory=dict)
    timeout_ms: int = 30000
    skip: bool = False


@dataclass
class Workflow:
    """工作流定义"""
    name: str
    description: str = ""
    steps: List[TestStep] = field(default_factory=list)
    variables: Dict[str, Any] = field(default_factory=dict)
    timeout_ms: int = 120000


@dataclass
class TestSuite:
    """测试套件"""
    name: str
    description: str = ""
    tests: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    timeout_ms: int = 300000


class SystemTestEngine:
    """系统测试引擎（单例）"""
    
    _instance = None
    suites: Dict[str, TestSuite] = {}
    workflows: Dict[str, Workflow] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """初始化"""
        # P1 修复: 测试数据路径绑定到 clawx_assistant 包根目录
        # __file__ 是 enhancements/week20_testing/system_test_engine.py
        # parents[0]=week20_testing, parents[1]=enhancements, parents[2]=clawx_assistant
        current_file = Path(__file__)
        base_dir = current_file.parent.parent.parent
        self.base_dir = base_dir
        self.suites_dir = base_dir / 'tests' / 'suites'
        self.workflows_dir = base_dir / 'tests' / 'workflows'
        self.e2e_dir = base_dir / 'tests' / 'e2e'
        # 确保目录存在
        self.suites_dir.mkdir(parents=True, exist_ok=True)
        self.workflows_dir.mkdir(parents=True, exist_ok=True)
        self.e2e_dir.mkdir(parents=True, exist_ok=True)
        self._load_suites()
        self._load_workflows()
    
    def _load_suites(self):
        """加载所有测试套件"""
        self.suites.clear()
        for yaml_file in self.suites_dir.glob('*.yaml'):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                suite = TestSuite(
                    name=data.get('name', yaml_file.stem),
                    description=data.get('description', ''),
                    tests=data.get('tests', []),
                    tags=data.get('tags', []),
                    timeout_ms=data.get('timeout_ms', 300000)
                )
                self.suites[suite.name] = suite
            except Exception as e:
                print(f"⚠️  加载套件失败 {yaml_file}: {e}")
    
    def _load_workflows(self):
        """加载所有工作流"""
        self.workflows.clear()
        for yaml_file in self.workflows_dir.glob('*.yaml'):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                steps = []
                for s in data.get('steps', []):
                    step = TestStep(
                        skill=s.get('skill', ''),
                        args=s.get('args', {}),
                        assert_=s.get('assert', {}),
                        timeout_ms=s.get('timeout_ms', 30000),
                        skip=s.get('skip', False)
                    )
                    steps.append(step)
                wf = Workflow(
                    name=data.get('name', yaml_file.stem),
                    description=data.get('description', ''),
                    steps=steps,
                    variables=data.get('variables', {}),
                    timeout_ms=data.get('timeout_ms', 120000)
                )
                self.workflows[wf.name] = wf
            except Exception as e:
                print(f"⚠️  加载工作流失败 {yaml_file}: {e}")
    
    def list_suites(self) -> List[TestSuite]:
        """列出所有测试套件"""
        return list(self.suites.values())
    
    def list_workflows(self) -> List[Workflow]:
        """列出所有工作流"""
        return list(self.workflows.values())
    
    def _result_to_dict(self, result_obj) -> Dict:
        """将 SkillTester 返回的 TestResult 对象统一转换为 dict"""
        if isinstance(result_obj, dict):
            return result_obj
        return {
            'test_name': getattr(result_obj, 'test_name', 'unknown'),
            'success': getattr(result_obj, 'success', False),
            'duration_ms': getattr(result_obj, 'duration_ms', 0),
            'message': getattr(result_obj, 'message', ''),
            'error': getattr(result_obj, 'error', ''),
            'assertions': getattr(result_obj, 'assertions', [])
        }
    
    def run_suite(self, suite_name: str) -> Dict:
        """运行测试套件"""
        if suite_name not in self.suites:
            return {"success": False, "error": f"套件不存在: {suite_name}"}
        
        suite = self.suites[suite_name]
        tester = _get_tester()
        agent = _get_agent()
        
        results = []
        total_duration = 0
        
        lines = [
            f"🧪 运行测试套件: {suite.name}",
            f"📝 {suite.description}" if suite.description else "",
            "=" * 60
        ]
        
        root = getattr(self, 'base_dir', Path('.'))
        for test_path in suite.tests:
            # 支持通配符
            if '*' in test_path or '?' in test_path:
                matched = list(root.glob(test_path))
                paths_to_run = matched
            else:
                p = Path(test_path)
                paths_to_run = [p if p.is_absolute() else (root / p)]
            
            for path in paths_to_run:
                p = Path(path)
                if not p.exists():
                    lines.append(f"⚠️  跳过不存在: {p}")
                    continue
                
                if p.is_file():
                    test = tester.load_test_from_yaml(str(p))
                    if not test:
                        results.append({
                            'test_name': str(p),
                            'success': False,
                            'message': f'无法加载测试: {p}',
                            'duration_ms': 0
                        })
                        lines.append(f"❌ 无法加载: {p}")
                        continue
                    
                    result_obj = tester.run_test(test, agent.command_system)
                    result = self._result_to_dict(result_obj)
                    results.append(result)
                    total_duration += result.get('duration_ms', 0)
                    status = "✅" if result.get('success') else "❌"
                    lines.append(f"{status} {result.get('test_name')} ({result.get('duration_ms')}ms)")
                elif p.is_dir():
                    tests = tester.load_tests_from_dir(str(p))
                    if not tests:
                        lines.append(f"⚠️  目录无测试: {p}")
                        continue
                    
                    for test in tests:
                        if not test.enabled:
                            continue
                        r_obj = tester.run_test(test, agent.command_system)
                        r = self._result_to_dict(r_obj)
                        results.append(r)
                        total_duration += r.get('duration_ms', 0)
                        status = "✅" if r.get('success') else "❌"
                        lines.append(f"  {status} {r.get('test_name')} ({r.get('duration_ms')}ms)")
                else:
                    lines.append(f"⚠️  跳过不存在: {p}")
        
        passed = sum(1 for r in results if r.get('success'))
        failed = len(results) - passed
        
        lines.extend([
            "=" * 60,
            f"📊 套件结果: {passed} 通过, {failed} 失败",
            f"⏱️  总耗时: {total_duration} ms"
        ])
        
        return {
            "success": failed == 0,
            "output": "\n".join(lines),
            "results": results,
            "stats": {"passed": passed, "failed": failed, "total": len(results)}
        }
    
    def run_workflow(self, workflow_name: str, context_vars: Optional[Dict] = None) -> Dict:
        """运行工作流（多技能串联）"""
        if workflow_name not in self.workflows:
            return {"success": False, "error": f"工作流不存在: {workflow_name}"}
        
        wf = self.workflows[workflow_name]
        tester = _get_tester()
        agent = _get_agent()
        
        lines = [
            f"🔗 运行工作流: {wf.name}",
            f"📝 {wf.description}" if wf.description else "",
            f"🎯 步骤数: {len(wf.steps)}",
            "=" * 60
        ]
        
        results = []
        total_duration = 0
        variables = wf.variables.copy()
        if context_vars:
            variables.update(context_vars)
        
        for i, step in enumerate(wf.steps, 1):
            if step.skip:
                lines.append(f"⏭️  步骤 {i}: {step.skill} (跳过)")
                continue
            
            lines.append(f"▶️  步骤 {i}: {step.skill}")
            start = datetime.now()
            
            try:
                args = self._substitute_variables(step.args, variables)
                result = agent.command_system.execute_command(step.skill, args)
                duration = (datetime.now() - start).total_seconds() * 1000
                
                tester.record_execution(step.skill)
                variables[f"step{i}_result"] = result
                variables["last_result"] = result
                
                ok, met, failed_asserts = self._eval_assertions(result, step.assert_)
                
                results.append({
                    'step': i,
                    'skill': step.skill,
                    'success': ok,
                    'duration_ms': duration,
                    'assertions_met': met,
                    'assertions_failed': failed_asserts
                })
                
                status = "✅" if ok else "❌"
                lines.append(f"  {status} 耗时: {duration:.0f}ms")
                if not ok and failed_asserts:
                    for fmsg in failed_asserts[:2]:
                        lines.append(f"    - {fmsg}")
                
                total_duration += duration
                
                if not ok and step.assert_.get('halt_on_failure', True):
                    lines.append("🚨 工作流中止（断言失败）")
                    break
                    
            except Exception as e:
                duration = (datetime.now() - start).total_seconds() * 1000
                lines.append(f"❌ 异常: {e} (耗时 {duration:.0f}ms)")
                results.append({
                    'step': i,
                    'skill': step.skill,
                    'success': False,
                    'duration_ms': duration,
                    'error': str(e)
                })
                break
        
        passed = sum(1 for r in results if r.get('success'))
        failed = len(results) - passed
        
        lines.extend([
            "=" * 60,
            f"📊 工作流结果: {passed} 步骤成功, {failed} 步骤失败",
            f"⏱️  总耗时: {total_duration:.0f} ms"
        ])
        
        return {
            "success": failed == 0,
            "output": "\n".join(lines),
            "results": results,
            "variables": variables
        }
    
    def _substitute_variables(self, args: Dict, variables: Dict) -> Dict:
        """变量替换：{{var}} -> variables[var]"""
        def substitute(value):
            if isinstance(value, str):
                import re
                pattern = r'\{\{([^}]+)\}\}'
                while re.search(pattern, value):
                    value = re.sub(pattern, lambda m: str(variables.get(m.group(1), m.group(0))), value)
                return value
            elif isinstance(value, dict):
                return {k: substitute(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [substitute(v) for v in value]
            else:
                return value
        
        return substitute(args)
    
    def _eval_assertions(self, result: Dict, assertion: Dict) -> tuple[bool, List[str], List[str]]:
        """评估断言"""
        tester = _get_tester()
        return tester._run_assertions(result, type('Assertion', (), assertion)())


# P0 修复: 单一 _get_agent() ，优先使用 _current_assistant 单例
def _get_agent():
    """获取 agent 实例（优先用全局单例）"""
    try:
        from clawx_integration import _current_assistant
        if _current_assistant is not None:
            return _current_assistant
    except Exception:
        pass
    
    from clawx_integration import ClawXAssistant
    return ClawXAssistant()


# 全局引擎实例
_engine_instance = None


def get_engine() -> SystemTestEngine:
    """获取全局测试引擎"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = SystemTestEngine()
    return _engine_instance


# ============= 命令处理器 =============

def skill_suite_command(args: dict = None, context=None):
    """测试套件命令"""
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    engine = get_engine()
    
    # 列出套件
    if '--list' in parts or not parts:
        suites = engine.list_suites()
        lines = ["📋 可用测试套件:"]
        for s in suites:
            lines.append(f"  • {s.name} ({len(s.tests)} 个测试)")
        return {"success": True, "output": "\n".join(lines)}
    
    # 运行套件: /skill_suite --run <suite_name>
    if '--run' in parts:
        idx = parts.index('--run')
        if idx + 1 < len(parts):
            suite_name = parts[idx + 1]
            result = engine.run_suite(suite_name)
            return result
        else:
            return {"success": False, "error": "缺少套件名称"}
    
    # 兼容：直接使用第一个非标志参数作为套件名
    suite_name = parts[0]
    result = engine.run_suite(suite_name)
    return result


def skill_workflow_command(args: dict = None, context=None):
    """工作流测试命令"""
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    engine = get_engine()
    
    # 列出工作流
    if '--list' in parts or not parts:
        wfs = engine.list_workflows()
        lines = ["🔗 可用工作流:"]
        for w in wfs:
            lines.append(f"  • {w.name} ({len(w.steps)} 步骤)")
        return {"success": True, "output": "\n".join(lines)}
    
    # 运行工作流
    workflow_name = parts[0]
    ctx_vars = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1)
            ctx_vars[k] = v
    
    result = engine.run_workflow(workflow_name, ctx_vars if ctx_vars else None)
    return result
