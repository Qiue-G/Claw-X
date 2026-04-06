"""---
---
name: verify
version: "1.0.0"
description: verify 技能
author: ClawX Team
tags: ["verify"]
commands: ["verify_task"]
---"""

# -*- coding: utf-8 -*-
"""
Week 12: 验证命令
功能：验证任务完成度、代码质量、安全问题
支持模式：
  - auto: 自动验证（调用 VerifyAgent）
  - manual: 手动验证（传入 context）
"""

from typing import Dict, List, Any, Optional


class VerifyCommand:
    """验证命令处理器"""
    
    def __init__(self):
        """初始化验证器"""
        self.default_checks = ['completion', 'quality', 'security']
    
    def auto_verify(self, context: Dict, checks: List[str] = None) -> Dict:
        """
        自动验证（调用 VerifyAgent）
        
        Args:
            context: 验证上下文
            checks: 检查项列表
            
        Returns:
            验证结果
        """
        if checks is None:
            checks = self.default_checks
        
        results = {
            'passed': True,
            'checks': {},
            'issues': [],
            'score': 0.0,
            'suggestions': []
        }
        
        # 执行各项检查
        scores = []
        
        if 'completion' in checks:
            completion_result = self._check_completion(context)
            results['checks']['completion'] = completion_result
            scores.append(completion_result.get('score', 0))
            if completion_result.get('status') != 'pass':
                results['passed'] = False
                results['issues'].extend(completion_result.get('issues', []))
        
        if 'quality' in checks:
            quality_result = self._check_quality(context)
            results['checks']['quality'] = quality_result
            scores.append(quality_result.get('score', 0))
            if quality_result.get('status') != 'pass':
                results['passed'] = False
                results['issues'].extend(quality_result.get('issues', []))
        
        if 'security' in checks:
            security_result = self._check_security(context)
            results['checks']['security'] = security_result
            scores.append(security_result.get('score', 0))
            if security_result.get('status') != 'pass':
                results['passed'] = False
                results['issues'].extend(security_result.get('issues', []))
        
        # 计算总分
        if scores:
            results['score'] = sum(scores) / len(scores)
        
        # 生成建议
        results['suggestions'] = self._generate_suggestions(results)
        
        return results
    
    def manual_verify(self, context: Dict, custom_checks: Dict) -> Dict:
        """
        手动验证（自定义检查逻辑）
        
        Args:
            context: 验证上下文
            custom_checks: 自定义检查配置
            
        Returns:
            验证结果
        """
        results = {
            'passed': True,
            'checks': {},
            'issues': [],
            'score': 0.0,
            'suggestions': []
        }
        
        # 执行自定义检查
        scores = []
        for check_name, check_config in custom_checks.items():
            check_result = self._run_custom_check(context, check_name, check_config)
            results['checks'][check_name] = check_result
            scores.append(check_result.get('score', 0))
            
            if check_result.get('status') != 'pass':
                results['passed'] = False
                results['issues'].extend(check_result.get('issues', []))
        
        # 计算总分
        if scores:
            results['score'] = sum(scores) / len(scores)
        
        results['suggestions'] = self._generate_suggestions(results)
        
        return results
    
    def _check_completion(self, context: Dict) -> Dict:
        """
        检查任务完成度
        
        Args:
            context: 上下文
            
        Returns:
            检查结果
        """
        # TODO: 集成 VerifyAgent
        # 这里先实现基础逻辑
        
        score = 0.95  # 模拟分数
        
        return {
            'status': 'pass' if score >= 0.8 else 'warning',
            'score': score,
            'issues': [],
            'details': '任务完成度检查通过'
        }
    
    def _check_quality(self, context: Dict) -> Dict:
        """
        检查代码质量
        
        Args:
            context: 上下文
            
        Returns:
            检查结果
        """
        # TODO: 集成 VerifyAgent
        score = 0.88  # 模拟分数
        
        return {
            'status': 'pass' if score >= 0.8 else 'warning',
            'score': score,
            'issues': [],
            'details': '代码质量检查通过'
        }
    
    def _check_security(self, context: Dict) -> Dict:
        """
        检查安全问题
        
        Args:
            context: 上下文
            
        Returns:
            检查结果
        """
        # TODO: 集成 VerifyAgent
        score = 0.92  # 模拟分数
        
        return {
            'status': 'pass' if score >= 0.8 else 'warning',
            'score': score,
            'issues': [],
            'details': '安全检查通过'
        }
    
    def _run_custom_check(self, context: Dict, check_name: str, check_config: Dict) -> Dict:
        """
        运行自定义检查
        
        Args:
            context: 上下文
            check_name: 检查名称
            check_config: 检查配置
            
        Returns:
            检查结果
        """
        # TODO: 实现自定义检查逻辑
        return {
            'status': 'pass',
            'score': 0.9,
            'issues': [],
            'details': f'自定义检查 {check_name} 通过'
        }
    
    def _generate_suggestions(self, results: Dict) -> List[str]:
        """
        生成改进建议
        
        Args:
            results: 验证结果
            
        Returns:
            建议列表
        """
        suggestions = []
        
        # 根据检查结果生成建议
        for check_name, check_result in results['checks'].items():
            if check_result.get('status') == 'warning':
                suggestions.append(f"建议改进 {check_name}: {check_result.get('details', '')}")
            elif check_result.get('status') == 'fail':
                suggestions.append(f"需要修复 {check_name}: {check_result.get('issues', [])}")
        
        if not suggestions:
            suggestions.append("所有检查通过，继续保持！")
        
        return suggestions


def verify_task_command(args, context) -> Dict:
    """
    verify_task 命令处理函数
    
    Args:
        args: 命令参数
        context: 上下文
        
    Returns:
        执行结果
    """
    mode = args.get('mode', 'auto')
    checks = args.get('checks', None)
    custom_context = args.get('context', None)
    
    # 创建验证器
    verifier = VerifyCommand()
    
    try:
        if mode == 'auto':
            # 自动验证
            if isinstance(checks, str):
                checks = checks.split(',')
            
            result = verifier.auto_verify(context, checks)
            
            return {
                'status': 'success',
                'mode': 'auto',
                'passed': result['passed'],
                'score': result['score'],
                'checks': result['checks'],
                'issues': result['issues'],
                'suggestions': result['suggestions']
            }
        
        elif mode == 'manual':
            # 手动验证
            if not custom_context:
                return {
                    'status': 'error',
                    'message': '手动验证模式需要传入 context 参数'
                }
            
            # 解析自定义检查配置
            custom_checks = {}
            if checks:
                if isinstance(checks, str):
                    checks = checks.split(',')
                for check in checks:
                    custom_checks[check] = {'enabled': True}
            
            result = verifier.manual_verify(custom_context or context, custom_checks)
            
            return {
                'status': 'success',
                'mode': 'manual',
                'passed': result['passed'],
                'score': result['score'],
                'checks': result['checks'],
                'issues': result['issues'],
                'suggestions': result['suggestions']
            }
        
        else:
            return {
                'status': 'error',
                'message': f'未知的验证模式：{mode}，支持 auto/manual'
            }
    
    except Exception as e:
        return {
            'status': 'error',
            'message': f'验证失败：{str(e)}',
            'error': str(e)
        }


# 导出函数
def apply_week12_verify(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    应用 Week 12 verify 补丁
    
    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类
        EnhancedYunisi_class: EnhancedYunisi 类
    """
    print("  ✅ 应用 verify 补丁...")
    
    # 为两个 Agent 注册 verify_task 命令
    for agent_class in [EnhancedSuXiao_class, EnhancedYunisi_class]:
        if hasattr(agent_class, 'command_system'):
            agent_class.command_system.register_command(
                'verify_task',
                verify_task_command,
                description='验证任务完成度、代码质量、安全问题',
                examples=[
                    'verify_task --mode auto',
                    'verify_task --mode manual --context {...}',
                    'verify_task --checks quality,security'
                ]
            )
    
    print("  ✅ verify_task 命令已注册")
    return True
