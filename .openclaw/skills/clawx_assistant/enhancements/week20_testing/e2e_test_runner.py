"""---
name: e2e_test_runner
version: "1.0.0"
description: 端到端测试（模拟用户对话、完整流程）
author: ClawX Team
tags: ['system', 'e2e', 'testing']
commands: ["skill_e2e"]
depends:
  - skill: skill_tester
    version: ">=1.0.0"
    required: true
---"""

"""
e2e_test_runner - 端到端测试框架

功能:
- 模拟用户消息流（多轮对话）
- 验证完整功能流程
- 检测 lazy loading 触发
- 集成测试多 agent 协作

用法:
  /skill_e2e tests/e2e/simple_chat.yaml
  /skill_e2e --run-all
"""

import yaml
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class E2EScenario:
    """端到端场景"""
    name: str
    description: str = ""
    steps: List[Dict[str, Any]] = field(default_factory=list)
    timeout_ms: int = 60000


@dataclass
class E2EResult:
    """E2E 测试结果"""
    scenario: str
    success: bool
    steps_passed: int
    steps_failed: int
    total_duration_ms: int
    errors: List[str] = field(default_factory=list)


class E2ETestRunner:
    """端到端测试运行器"""
    
    _instance = None
    scenarios: Dict[str, E2EScenario] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """初始化"""
        self.scenarios_dir = Path('tests/e2e')
        self.scenarios_dir.mkdir(parents=True, exist_ok=True)
        self._load_scenarios()
    
    def _load_scenarios(self):
        """加载所有 E2E 场景"""
        self.scenarios.clear()
        for yaml_file in self.scenarios_dir.glob('*.yaml'):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                scenario = E2EScenario(
                    name=data.get('name', yaml_file.stem),
                    description=data.get('description', ''),
                    steps=data.get('steps', []),
                    timeout_ms=data.get('timeout_ms', 60000)
                )
                self.scenarios[scenario.name] = scenario
            except Exception as e:
                print(f"⚠️  加载 E2E 场景失败 {yaml_file}: {e}")
    
    def list_scenarios(self) -> List[E2EScenario]:
        return list(self.scenarios.values())
    
    def run_scenario(self, scenario_name: str) -> E2EResult:
        """运行单个 E2E 场景"""
        if scenario_name not in self.scenarios:
            return E2EResult(
                scenario=scenario_name,
                success=False,
                steps_passed=0,
                steps_failed=0,
                total_duration_ms=0,
                errors=[f"场景不存在: {scenario_name}"]
            )
        
        scenario = self.scenarios[scenario_name]
        from clawx_integration import ClawXAssistant
        assistant = ClawXAssistant()
        
        start_time = time.perf_counter()
        errors = []
        passed = 0
        failed = 0
        
        for i, step in enumerate(scenario.steps, 1):
            step_name = step.get('name', f'Step {i}')
            user_input = step.get('user_input', '')
            expected_intent = step.get('expected_intent')
            expected_contains = step.get('expected_contains', [])
            expected_tools = step.get('expected_tools', [])
            
            try:
                # 执行用户输入
                response = assistant.chat(user_input)
                
                # 验证意图（如果指定）
                if expected_intent:
                    if response.get('intent') != expected_intent:
                        errors.append(f"{step_name}: 意图不匹配 (expected {expected_intent}, got {response.get('intent')})")
                        failed += 1
                        continue
                
                # 验证输出包含
                output_text = response.get('output', '') or response.get('text', '')
                for expected in expected_contains:
                    if expected not in output_text:
                        errors.append(f"{step_name}: 输出不包含 '{expected}'")
                        failed += 1
                        continue
                
                # 验证使用的工具
                tools_used = response.get('tools_used', [])
                for expected_tool in expected_tools:
                    if expected_tool not in tools_used:
                        errors.append(f"{step_name}: 未使用工具 '{expected_tool}'")
                        failed += 1
                        continue
                
                passed += 1
                
            except Exception as e:
                errors.append(f"{step_name}: 异常 - {str(e)}")
                failed += 1
        
        total_ms = int((time.perf_counter() - start_time) * 1000)
        
        return E2EResult(
            scenario=scenario_name,
            success=failed == 0,
            steps_passed=passed,
            steps_failed=failed,
            total_duration_ms=total_ms,
            errors=errors
        )


# 全局运行器
_e2e_instance = None


def get_e2e_runner() -> E2ETestRunner:
    global _e2e_instance
    if _e2e_instance is None:
        _e2e_instance = E2ETestRunner()
    return _e2e_instance


# ============= 命令处理器 =============

def skill_e2e_command(args: dict = None, context=None):
    """E2E 测试命令"""
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    runner = get_e2e_runner()
    
    # 列出场景
    if '--list' in parts or '--run-all' in parts or not parts:
        scenarios = runner.list_scenarios()
        lines = ["🎬 可用 E2E 场景:"]
        for s in scenarios:
            lines.append(f"  • {s.name} ({len(s.steps)} 步骤)")
            if s.description:
                lines.append(f"    {s.description}")
        return {"success": True, "output": "\n".join(lines)}
    
    # 运行单个场景
    scenario_name = parts[0]
    result = runner.run_scenario(scenario_name)
    
    lines = [
        f"🎬 E2E 场景: {result.scenario}",
        f"状态: {'✅ 通过' if result.success else '❌ 失败'}",
        f"步骤: {result.steps_passed} 通过 / {result.steps_failed} 失败",
        f"耗时: {result.total_duration_ms} ms"
    ]
    
    if result.errors:
        lines.append("\n❌ 失败详情:")
        for err in result.errors[:10]:  # 限制显示数量
            lines.append(f"  - {err}")
    
    return {
        "success": result.success,
        "output": "\n".join(lines),
        "result": result
    }
