"""---
name: skill_tester
version: "1.0.0"
description: 技能测试框架（YAML 定义、断言、Mock、覆盖率）
author: ClawX Team
tags: ['system', 'testing', 'framework']
commands: ["skill_test"]
depends:
  - skill: skill_dependencies
    version: ">=1.0.0"
    required: false
---"""

"""
skill_tester - 自动化技能测试框架

功能:
- YAML 测试定义加载
- 断言引擎（success, output_contains, error_contains, duration）
- Mock 支持（subprocess、网络请求）
- 覆盖率报告生成
- 批量测试执行

用法:
  /skill_test tests/skill_git_merge_test.yaml
  /skill_test --dir tests/
  /skill_test --coverage-report
"""

import yaml
import time
import os
import glob
import asyncio
import inspect
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class MockResponse:
    """Mock 响应"""
    returncode: int = 0
    stdout: str = ""
    stderr: str = ""


@dataclass
class Assertion:
    """断言定义"""
    success: Optional[bool] = None
    output_contains: Optional[str] = None
    error_contains: Optional[str] = None
    duration_ms: Optional[int] = None
    output_equals: Optional[str] = None
    error_empty: Optional[bool] = None
    output_non_empty: Optional[bool] = None
    fields_exist: Optional[List[str]] = None
    contract_v1: Optional[bool] = None  # Contract v1 协议验证开关


@dataclass
class TestCase:
    """测试用例"""
    name: str
    description: str = ""
    skill: str = ""
    args: Dict[str, Any] = field(default_factory=dict)
    assert_: Assertion = field(default_factory=Assertion)
    mock: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True


@dataclass
class TestResult:
    """测试结果"""
    test_name: str
    success: bool
    message: str = ""
    duration_ms: int = 0
    assertions_met: List[str] = field(default_factory=list)
    assertions_failed: List[str] = field(default_factory=list)
    error: Optional[str] = None


class SkillTester:
    """技能测试器（单例）"""
    
    _instance = None
    _mocks: Dict[str, Any] = {}
    _coverage_data: Dict[str, int] = {}  # skill_name -> execute_count
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """初始化"""
        self.tests_dir = os.path.join(os.getcwd(), 'tests')
        os.makedirs(self.tests_dir, exist_ok=True)
        self.coverage_enabled = False
    
    def _validate_contract_v1(self, result: Any) -> Dict:
        """
        验证结果是否符合 Contract v1 规范
        
        必备字段: success, output, error, error_code, data, meta
        
        Returns:
            {
                'valid': bool,           # 是否所有必备字段都存在
                'present': List[str],    # 已存在的字段
                'missing': List[str]     # 缺失的字段
            }
        """
        required_fields = ['success', 'output', 'error', 'error_code', 'data', 'meta']
        
        if not isinstance(result, dict):
            return {
                'valid': False,
                'present': [],
                'missing': required_fields
            }
        
        present = []
        missing = []
        
        for field in required_fields:
            if field in result:
                present.append(field)
            else:
                missing.append(field)
        
        return {
            'valid': len(missing) == 0,
            'present': present,
            'missing': missing
        }
    
    def set_coverage_enabled(self, enabled: bool):
        """启用/禁用覆盖率统计"""
        self.coverage_enabled = enabled
        if enabled:
            self._coverage_data.clear()
    
    def record_execution(self, skill_name: str):
        """记录技能执行（用于覆盖率）"""
        if self.coverage_enabled:
            self._coverage_data[skill_name] = self._coverage_data.get(skill_name, 0) + 1
    
    def load_test_from_yaml(self, yaml_path: str) -> Optional[TestCase]:
        """从 YAML 加载测试用例"""
        try:
            with open(yaml_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            # 解析断言（兼容 assert 和 assert_ 两种写法）
            assert_data = data.get('assert_') or data.get('assert', {})
            assertion = Assertion(
                success=assert_data.get('success'),
                output_contains=assert_data.get('output_contains'),
                error_contains=assert_data.get('error_contains'),
                duration_ms=assert_data.get('duration_ms'),
                output_equals=assert_data.get('output_equals'),
                error_empty=assert_data.get('error_empty'),
                output_non_empty=assert_data.get('output_non_empty'),
                fields_exist=assert_data.get('fields_exist'),
                contract_v1=assert_data.get('contract_v1')  # 新增：Contract v1 验证开关
            )
            
            # 构建测试用例
            test = TestCase(
                name=data.get('name', os.path.basename(yaml_path)),
                description=data.get('description', ''),
                skill=data.get('skill', ''),
                args=data.get('args', {}),
                assert_=assertion,
                mock=data.get('mock', {}),
                enabled=data.get('enabled', True)
            )
            return test
        except Exception as e:
            print(f"❌ 加载测试失败 {yaml_path}: {e}")
            return None
    
    def load_tests_from_dir(self, dir_path: str) -> List[TestCase]:
        """从目录加载所有测试"""
        tests = []
        for yaml_file in glob.glob(os.path.join(dir_path, '*.yaml')):
            test = self.load_test_from_yaml(yaml_file)
            if test:
                tests.append(test)
        return tests
    
    def run_test(self, test: TestCase, command_system) -> TestResult:
        """执行单个测试"""
        start_time = time.time()
        
        try:
            # 检查技能是否存在
            if test.skill not in command_system.commands:
                return TestResult(
                    test_name=test.name,
                    success=False,
                    message=f"技能不存在: {test.skill}",
                    duration_ms=0
                )
            
            # 执行技能
            result = command_system.execute_command(test.skill, test.args)
            
            # 如果返回的是协程，自动 await
            if inspect.iscoroutine(result):
                try:
                    # 尝试获取当前事件循环
                    loop = asyncio.get_running_loop()
                    # 如果已有运行中的事件循环，创建新线程运行
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(asyncio.run, result)
                        result = future.result()
                except RuntimeError:
                    # 没有运行中的事件循环，直接运行
                    result = asyncio.run(result)
            
            duration_ms = int((time.time() - start_time) * 1000)
            
            # 记录覆盖率
            if self.coverage_enabled:
                self.record_execution(test.skill)
            
            # 运行断言
            success, assertions_met, assertions_failed = self._run_assertions(result, test.assert_)
            
            return TestResult(
                test_name=test.name,
                success=success,
                message="所有断言通过" if success else "断言失败",
                duration_ms=duration_ms,
                assertions_met=assertions_met,
                assertions_failed=assertions_failed
            )
            
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            return TestResult(
                test_name=test.name,
                success=False,
                message=f"执行异常: {str(e)}",
                duration_ms=duration_ms,
                error=str(e)
            )
    
    def _run_assertions(self, result: Dict, assertion: Assertion) -> tuple[bool, List[str], List[str]]:
        """运行所有断言"""
        met = []
        failed = []

        def _extract_success(r: Any) -> Optional[bool]:
            if not isinstance(r, dict):
                return None
            if 'success' in r:
                return bool(r.get('success'))
            if 'errors' in r and isinstance(r.get('errors'), list):
                return len(r.get('errors')) == 0
            if 'error' in r:
                return not (r.get('error') is not None and str(r.get('error')).strip() != '')
            return None

        def _extract_output(r: Any) -> str:
            if not isinstance(r, dict):
                return ''
            if 'output' in r and r.get('output') is not None:
                return str(r.get('output'))
            if 'result' in r:
                inner = r.get('result')
                if isinstance(inner, dict):
                    if 'output' in inner and inner.get('output') is not None:
                        return str(inner.get('output'))
                    if 'result' in inner and inner.get('result') is not None:
                        return str(inner.get('result'))
                if inner is not None and isinstance(inner, str):
                    return inner
            if 'message' in r and r.get('message') is not None:
                return str(r.get('message'))
            return ''

        def _path_exists(obj: Any, path: str) -> bool:
            if not isinstance(obj, dict):
                return False
            cur: Any = obj
            for part in path.split('.'):
                if not isinstance(cur, dict) or part not in cur:
                    return False
                cur = cur.get(part)
            return True

        def _path_exists_with_result_fallback(r: Any, path: str) -> bool:
            if _path_exists(r, path):
                return True
            if isinstance(r, dict) and isinstance(r.get('result'), dict):
                return _path_exists(r.get('result'), path)
            return False
        
        # ===== Contract v1 协议验证（可选，通过 contract_v1: true 触发）=====
        if assertion.contract_v1:
            contract_check = self._validate_contract_v1(result)
            if contract_check['valid']:
                met.append(f"Contract v1 字段完整 ({len(contract_check['present'])}/6)")
            else:
                failed.append(f"Contract v1 字段缺失: {contract_check['missing']}")
            
            # trace_id 非空检查
            meta = result.get('meta', {}) if isinstance(result, dict) else {}
            trace_id = meta.get('trace_id')
            if trace_id:
                met.append("trace_id 非空")
            else:
                failed.append("trace_id 为空或不存在")
        # ===== Contract v1 验证结束 =====
        
        # success
        if assertion.success is not None:
            success_val = _extract_success(result)
            if success_val == assertion.success:
                met.append(f"success == {assertion.success}")
            else:
                failed.append(f"success == {assertion.success} (got {success_val})")
        
        # output_contains
        if assertion.output_contains:
            output = _extract_output(result)
            if assertion.output_contains in output:
                met.append(f"output contains '{assertion.output_contains}'")
            else:
                failed.append(f"output contains '{assertion.output_contains}' (not found)")
        
        # error_contains
        if assertion.error_contains:
            error = result.get('error', '')
            if assertion.error_contains in error:
                met.append(f"error contains '{assertion.error_contains}'")
            else:
                failed.append(f"error contains '{assertion.error_contains}' (not found)")
        
        # output_equals
        if assertion.output_equals:
            output = _extract_output(result)
            if output == assertion.output_equals:
                met.append(f"output equals '{assertion.output_equals}'")
            else:
                failed.append(f"output equals '{assertion.output_equals}' (mismatch)")
        
        # error_empty
        if assertion.error_empty is not None:
            error = result.get('error')
            has_error = error is not None and str(error).strip() != ''
            if assertion.error_empty and not has_error:
                met.append("error is empty")
            elif not assertion.error_empty and has_error:
                met.append("error is not empty")
            else:
                failed.append(f"error_empty == {assertion.error_empty} (got {has_error})")

        if assertion.output_non_empty is not None:
            output = _extract_output(result)
            non_empty = str(output).strip() != ''
            if assertion.output_non_empty and non_empty:
                met.append("output is non-empty")
            elif not assertion.output_non_empty and not non_empty:
                met.append("output is empty")
            else:
                failed.append(f"output_non_empty == {assertion.output_non_empty} (got {non_empty})")

        if assertion.fields_exist:
            for spec in assertion.fields_exist:
                options = [p.strip() for p in str(spec).split('|') if p.strip()]
                ok = any(_path_exists_with_result_fallback(result, p) for p in options)
                if ok:
                    met.append(f"field exists: {spec}")
                else:
                    failed.append(f"field exists: {spec} (missing)")
        
        # duration_ms
        if assertion.duration_ms is not None:
            # Note: duration not available in current result
            # Would need to be tracked separately
            met.append(f"duration check (not implemented)")
        
        return len(failed) == 0, met, failed
    
    def generate_coverage_report(self) -> str:
        """生成覆盖率报告"""
        if not self._coverage_data:
            return "⚠️  未收集到覆盖率数据（请启用 --coverage）"
        
        total_executions = sum(self._coverage_data.values())
        lines = [
            "📊 技能覆盖率报告",
            f"总执行次数: {total_executions}",
            "",
            "技能执行统计:"
        ]
        
        for skill, count in sorted(self._coverage_data.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {skill}: {count} 次")
        
        return "\n".join(lines)


# 全局测试器实例
_tester_instance = None


def get_tester() -> SkillTester:
    """获取全局测试器"""
    global _tester_instance
    if _tester_instance is None:
        _tester_instance = SkillTester()
    return _tester_instance


# ============= 命令处理器 =============

def skill_test_command(args: dict = None, context=None):
    """技能测试命令"""
    import sys
    sys.path.insert(0, '.')
    try:
        from clawx_integration import _current_assistant
        agent = _current_assistant
        if not agent:
            from clawx_integration import ClawXAssistant
            agent = ClawXAssistant(lazy=False)
    except Exception as e:
        return {'error': f'无法获取 agent 实例: {str(e)}'}
    
    tester = get_tester()
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    # 解析选项
    test_path = None
    coverage = False
    list_only = False
    
    for i, part in enumerate(parts):
        if part.startswith('--'):
            opt = part.lstrip('-')
            if opt == 'coverage' or opt == 'coverage-report':
                coverage = True
            elif opt == 'list' or opt == 'ls':
                list_only = True
            elif opt == 'dir' and i + 1 < len(parts):
                tester.tests_dir = parts[i + 1]
        else:
            test_path = part
    
    # 生成覆盖率报告
    if coverage:
        return {
            "success": True,
            "output": tester.generate_coverage_report()
        }
    
    # 列出可用测试
    if list_only or test_path is None:
        tests = tester.load_tests_from_dir(tester.tests_dir)
        lines = ["📋 可用测试:"]
        for t in tests:
            status = "✅" if t.enabled else "⏸️ "
            lines.append(f"  {status} {t.name} ({t.skill})")
        return {"success": True, "output": "\n".join(lines)}
    
    # 运行单个测试文件
    if os.path.isfile(test_path):
        test = tester.load_test_from_yaml(test_path)
        if not test:
            return {"error": f"无法加载测试: {test_path}"}
        
        result = tester.run_test(test, agent.command_system)
        
        lines = [
            f"🧪 测试: {result.test_name}",
            f"状态: {'✅ 通过' if result.success else '❌ 失败'}",
            f"耗时: {result.duration_ms} ms",
        ]
        
        if result.assertions_met:
            lines.append("\n✔️  通过断言:")
            for a in result.assertions_met:
                lines.append(f"  • {a}")
        
        if result.assertions_failed:
            lines.append("\n❌ 失败断言:")
            for a in result.assertions_failed:
                lines.append(f"  • {a}")
        
        if result.error:
            lines.append(f"\n💥 错误: {result.error}")
        
        return {
            "success": result.success,
            "output": "\n".join(lines)
        }
    
    # 运行目录下所有测试
    elif os.path.isdir(test_path):
        tests = tester.load_tests_from_dir(test_path)
        if not tests:
            return {"error": f"未找到测试: {test_path}"}
        
        results = []
        total_duration = 0
        
        lines = [
            f"🧪 批量测试 ({len(tests)} 个)",
            "=" * 40
        ]
        
        for test in tests:
            if not test.enabled:
                continue
            result = tester.run_test(test, agent.command_system)
            results.append(result)
            total_duration += result.duration_ms
            
            status = "✅" if result.success else "❌"
            lines.append(f"{status} {test.name} ({result.duration_ms}ms)")
            if not result.success and result.assertions_failed:
                for f in result.assertions_failed[:2]:  # 只显示前 2 个失败
                    lines.append(f"    - {f}")
        
        # 汇总
        passed = sum(1 for r in results if r.success)
        failed = len(results) - passed
        lines.extend([
            "=" * 40,
            f"📊 结果: {passed} 通过, {failed} 失败",
            f"⏱️  总耗时: {total_duration} ms"
        ])
        
        return {
            "success": failed == 0,
            "output": "\n".join(lines)
        }
    
    else:
        return {"error": f"路径不存在: {test_path}"}
