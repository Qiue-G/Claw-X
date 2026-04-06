"""---
name: skill_composer
version: "1.0.0"
description: 技能组合系统（Pipeline 定义与执行）
author: ClawX Team
tags: ['system', 'composition', 'pipeline']
commands: ["compose", "pipeline"]
---"""

"""
skill_composer - 技能组合与流水线系统

功能:
- 将多个技能组合为新技能（/compose）
- 定义和执行流水线（/pipeline）
- 参数透传与映射
- 错误处理与回滚
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import yaml
import os
import time


@dataclass
class CompositionStep:
    """组合步骤"""
    skill_name: str
    args: Dict[str, Any] = field(default_factory=dict)
    on_error: str = 'abort'  # abort, rollback, continue
    rollback_steps: List['CompositionStep'] = field(default_factory=list)
    condition: Optional[str] = None  # 条件表达式（基于前序结果）


@dataclass
class Pipeline:
    """流水线定义"""
    name: str
    steps: List[CompositionStep]
    description: str = ""
    
    def execute(self, global_args: Dict[str, Any], command_system) -> Dict[str, Any]:
        """执行流水线"""
        results = []
        context = {'global': global_args, 'steps': []}
        
        for i, step in enumerate(self.steps, 1):
            # 检查条件
            if step.condition:
                if not self._evaluate_condition(step.condition, context):
                    continue
            
            # 合并参数：全局参数 + 步骤特定参数
            merged_args = self._merge_args(global_args, step.args)
            
            # 执行技能
            print(f"[Pipeline] 步骤 {i}: {step.skill_name}")
            result = command_system.execute_command(step.skill_name, merged_args)
            
            step_result = {
                'step': i,
                'skill': step.skill_name,
                'args': merged_args,
                'success': result.get('success', False),
                'output': result.get('output', ''),
                'error': result.get('error', None)
            }
            context['steps'].append(step_result)
            results.append(step_result)
            
            # 处理错误
            if not step_result['success']:
                if step.on_error == 'abort':
                    return {
                        'success': False,
                        'output': f"❌ 流水线在步骤 {i} 失败（{step.skill_name}）\n{step_result['error']}",
                        'failed_step': i,
                        'results': results
                    }
                elif step.on_error == 'rollback':
                    # 执行回滚步骤
                    rollback_ok = self._execute_rollback(step.rollback_steps, context, command_system)
                    if not rollback_ok:
                        return {
                            'success': False,
                            'output': f"❌ 回滚失败，流水线终止",
                            'failed_step': i,
                            'results': results
                        }
                    return {
                        'success': False,
                        'output': f"⚠️  步骤失败并已回滚（步骤 {i}）",
                        'failed_step': i,
                        'results': results
                    }
                # continue: 继续下一步
        
        # 全部成功
        return {
            'success': True,
            'output': f"✅ 流水线执行完成（{len(results)} 步）",
            'results': results
        }
    
    def _merge_args(self, global_args: Dict, step_args: Dict) -> Dict:
        """合并参数：step 优先覆盖 global"""
        merged = global_args.copy()
        merged.update(step_args)
        return merged
    
    def _evaluate_condition(self, condition: str, context: Dict) -> bool:
        """评估条件表达式（简化版）"""
        # 支持简单的变量引用，如 ${step.1.success}
        try:
            # 替换变量
            expr = condition
            if '${' in expr:
                # 简单替换 ${step.N.field}
                import re
                def repl(match):
                    ref = match.group(1)
                    parts = ref.split('.')
                    if parts[0] == 'step' and len(parts) >= 3:
                        step_idx = int(parts[1]) - 1
                        field = parts[2]
                        if step_idx < len(context['steps']):
                            return str(context['steps'][step_idx].get(field, ''))
                    return ''
                expr = re.sub(r'\$\{([^}]+)\}', repl, expr)
            
            # 评估为布尔表达式（仅支持 ==, !=, in）
            if '==' in expr:
                left, right = expr.split('==', 1)
                return left.strip() == right.strip()
            elif '!=' in expr:
                left, right = expr.split('!=', 1)
                return left.strip() != right.strip()
            else:
                return bool(expr)
        except:
            return False
    
    def _execute_rollback(self, rollback_steps: List[CompositionStep], 
                         context: Dict, command_system) -> bool:
        """执行回滚步骤"""
        for step in rollback_steps:
            result = command_system.execute_command(step.skill_name, step.args)
            if not result.get('success'):
                return False
        return True


class SkillComposer:
    """技能组合器（管理组合技能和流水线）"""
    
    def __init__(self, command_system):
        self.command_system = command_system
        self.compositions: Dict[str, List[CompositionStep]] = {}  # name -> steps
        self.pipelines: Dict[str, Pipeline] = {}
    
    def register_composition(self, name: str, steps: List[CompositionStep]):
        """注册组合技能"""
        self.compositions[name] = steps
    
    def register_pipeline(self, pipeline: Pipeline):
        """注册流水线"""
        self.pipelines[pipeline.name] = pipeline
    
    def load_pipeline_from_yaml(self, yaml_path: str) -> Optional[Pipeline]:
        """从 YAML 文件加载流水线"""
        try:
            with open(yaml_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            steps = []
            for step_data in data.get('steps', []):
                step = CompositionStep(
                    skill_name=step_data['skill'],
                    args=step_data.get('args', {}),
                    on_error=step_data.get('on_error', 'abort')
                )
                if 'rollback' in step_data:
                    step.rollback_steps = [
                        CompositionStep(**rb) for rb in step_data['rollback']
                    ]
                steps.append(step)
            
            pipeline = Pipeline(
                name=data['name'],
                steps=steps,
                description=data.get('description', '')
            )
            self.register_pipeline(pipeline)
            return pipeline
        except Exception as e:
            print(f"❌ 加载流水线失败: {e}")
            return None
    
    def execute_composition(self, name: str, args: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行组合技能"""
        if name not in self.compositions:
            return {'error': f'组合技能不存在: {name}'}
        
        steps = self.compositions[name]
        results = []
        for step in steps:
            # 合并参数（args 覆盖 step 的默认 args）
            merged_args = step.args.copy()
            if args:
                merged_args.update(args)
            
            result = self.command_system.execute_command(step.skill_name, merged_args)
            results.append({
                'skill': step.skill_name,
                'args': merged_args,
                'success': result.get('success', False),
                'output': result.get('output', ''),
                'error': result.get('error')
            })
            
            if not result.get('success'):
                # 第一个失败即终止
                break
        
        # 汇总结果
        success_count = sum(1 for r in results if r['success'])
        total_count = len(results)
        
        return {
            'success': all(r['success'] for r in results),
            'output': f"组合执行完成: {success_count}/{total_count} 成功",
            'results': results
        }
    
    def execute_pipeline(self, pipeline_name: str, args: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行流水线"""
        if pipeline_name not in self.pipelines:
            return {'error': f'流水线不存在: {pipeline_name}'}
        
        pipeline = self.pipelines[pipeline_name]
        return pipeline.execute(args or {}, self.command_system)


# 全局 composer 实例
_composer_instance = None


def get_composer() -> Optional[SkillComposer]:
    """获取全局组合器"""
    global _composer_instance
    return _composer_instance


def set_composer(composer: SkillComposer):
    """设置全局组合器"""
    global _composer_instance
    _composer_instance = composer


# ============= 命令处理器 =============

def compose_command(args: dict = None, context=None):
    """创建或执行组合技能"""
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
    
    composer = getattr(agent, '_skill_composer', None)
    if not composer:
        return {"error": "组合器未初始化"}
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    # 语法: /compose <name> = <skill1> + <skill2> + ...
    # 或: /compose <name> [args...]  (执行已注册的组合)
    
    if '=' in parts:
        # 定义组合
        name = parts[0]
        skills = parts[2:]  # 跳过 '='
        steps = []
        for sk in skills:
            if sk == '+':
                continue
            steps.append(CompositionStep(skill_name=sk))
        
        composer.register_composition(name, steps)
        return {
            "success": True,
            "output": f"✅ 已定义组合技能: {name}（{len(steps)} 步）"
        }
    else:
        # 执行已存在的组合
        if not parts:
            # 列出所有组合
            lines = ["📦 已注册组合技能:"]
            for name, steps in composer.compositions.items():
                lines.append(f"  {name}: {' + '.join(s.skill_name for s in steps)}")
            return {"success": True, "output": "\n".join(lines)}
        
        name = parts[0]
        exec_args = {}
        # 解析额外参数
        i = 1
        while i < len(parts):
            if parts[i].startswith('--'):
                key = parts[i].lstrip('-')
                if i + 1 < len(parts):
                    exec_args[key] = parts[i + 1]
                    i += 2
                else:
                    i += 1
            else:
                i += 1
        
        result = composer.execute_composition(name, exec_args)
        return result


def pipeline_command(args: dict = None, context=None):
    """执行或管理流水线"""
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
    
    composer = getattr(agent, '_skill_composer', None)
    if not composer:
        return {"error": "组合器未初始化"}
    
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    import shlex
    parts = shlex.split(arg_string) if arg_string else []
    
    if not parts:
        # 列出所有流水线
        lines = ["📋 可用流水线:"]
        for name, pl in composer.pipelines.items():
            steps_desc = ' → '.join(s.skill_name for s in pl.steps)
            lines.append(f"  {name}: {steps_desc}")
        return {"success": True, "output": "\n".join(lines)}
    
    # /pipeline <name> [args...]
    pipeline_name = parts[0]
    exec_args = {}
    
    # 解析参数
    i = 1
    while i < len(parts):
        if parts[i].startswith('--'):
            key = parts[i].lstrip('-')
            if i + 1 < len(parts):
                exec_args[key] = parts[i + 1]
                i += 2
            else:
                i += 1
        else:
            i += 1
    
    result = composer.execute_pipeline(pipeline_name, exec_args)
    return result
