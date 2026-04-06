# -*- coding: utf-8 -*-
"""
ClawX Core - L3: Command Aggregation
Manages command registration, permissions, configuration, and standardized output.
"""

import os
import yaml
import time
import json
import asyncio
import inspect
import uuid
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime

class StandardizedResponse:
    """Unified tool and command response format."""
    def __init__(self, version: str = "1.0"):
        self.version = version

    def create(self, 
               intent: str, 
               level: int, 
               tools_used: List[str], 
               result: Any, 
               metadata: Optional[Dict] = None, 
               errors: Optional[List[str]] = None) -> Dict:
        return {
            'version': self.version,
            'timestamp': datetime.now().isoformat(),
            'intent': intent,
            'evolution_level': level,
            'tools_used': tools_used,
            'result': result,
            'metadata': metadata or {},
            'errors': errors or []
        }

class ConfigManager:
    """Manages system and skill-level configurations."""
    def __init__(self, config_path: str = None):
        self.config_path = config_path or os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'system_config.yaml')
        self.config = self._load_config()

    def _load_config(self) -> Dict:
        default_config = {
            'system': {'lazy_load': {'enabled': True}},
            'memory': {'short_term': {'max_items': 100}},
            'tools': {'auto_register': True}
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f) or {}
                    return self._merge_configs(default_config, user_config)
            except Exception:
                return default_config
        return default_config

    def _merge_configs(self, default: Dict, user: Dict) -> Dict:
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split('.')
        val = self.config
        for k in keys:
            if isinstance(val, dict) and k in val: val = val[k]
            else: return default
        return val

class PermissionSystem:
    """Centralized security and permission control."""
    def __init__(self):
        self.rules = {}

    def check(self, command_name: str, context: Dict = None) -> bool:
        # Default implementation allows all, can be extended with ACLs
        return True

import inspect

from .cache import CacheManager
from .permission import PermissionManager, RiskLevel

class CommandAggregator:
    """Orchestrator for L3 Command Layer."""
    def __init__(self):
        self.config = ConfigManager()
        self.permissions = PermissionManager()
        self.cache = CacheManager(self.config.get('cache', {}) or {})
        self.response_builder = StandardizedResponse()
        self.commands: Dict[str, Callable] = {}
        self.registry_metadata: Dict[str, Dict] = {}
        
        # Week 21 Day 5: 性能基线记录器
        from .baseline import PerformanceBaseline
        self.baseline = PerformanceBaseline()

    def register_command(self, name: str, handler: Callable, metadata: Optional[Dict] = None, permissions: Optional[List] = None, description: str = '', examples: Optional[List] = None):
        """Register a new command with optional metadata (compatibility with legacy patches)."""
        self.commands[name] = handler
        self.registry_metadata[name] = metadata or {}
        self.registry_metadata[name].update({
            'permissions': permissions or [],
            'description': description,
            'examples': examples or []
        })

    def _ensure_trace_id(self, context: Optional[Dict]) -> Dict:
        ctx = context or {}
        if not isinstance(ctx, dict):
            ctx = {'_raw_context': ctx}
        trace_id = ctx.get('trace_id')
        if not trace_id:
            trace_id = uuid.uuid4().hex
            ctx['trace_id'] = trace_id
        return ctx

    def _extract_output(self, raw_result: Any) -> str:
        if raw_result is None:
            return ''
        if isinstance(raw_result, dict):
            if 'output' in raw_result and raw_result.get('output') is not None:
                return str(raw_result.get('output'))
            inner = raw_result.get('result')
            if isinstance(inner, dict):
                if 'output' in inner and inner.get('output') is not None:
                    return str(inner.get('output'))
                if 'result' in inner and inner.get('result') is not None:
                    return str(inner.get('result'))
            if 'message' in raw_result and raw_result.get('message') is not None:
                return str(raw_result.get('message'))
        return str(raw_result)

    def _infer_success_error(self, raw_result: Any) -> tuple[bool, Optional[str]]:
        if isinstance(raw_result, dict):
            if 'success' in raw_result:
                success_val = bool(raw_result.get('success'))
                err = raw_result.get('error')
                return success_val, str(err) if (err is not None and str(err).strip() != '') else None
            if 'errors' in raw_result and isinstance(raw_result.get('errors'), list):
                errors = [str(e) for e in raw_result.get('errors') if str(e).strip() != '']
                return len(errors) == 0, '; '.join(errors) if errors else None
            if 'error' in raw_result:
                err = raw_result.get('error')
                has_err = err is not None and str(err).strip() != ''
                return not has_err, str(err) if has_err else None
        return True, None

    def _invoke_handler(self, handler: Callable, args_dict: Dict[str, Any], context: Dict[str, Any], *args) -> Any:
        sig = inspect.signature(handler)
        params = sig.parameters

        if 'args' in params:
            if 'context' in params:
                return handler(args_dict or {}, context)
            return handler(args_dict or {})

        call_kwargs: Dict[str, Any] = {}
        if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()):
            call_kwargs.update(args_dict or {})
            call_kwargs['context'] = context
            return handler(*args, **call_kwargs)

        if 'context' in params:
            call_kwargs['context'] = context
        for name in params.keys():
            if name in (args_dict or {}):
                call_kwargs[name] = args_dict[name]
        return handler(*args, **call_kwargs)

    def _run_maybe_async(self, result_or_coro: Any) -> Any:
        if inspect.iscoroutine(result_or_coro):
            try:
                asyncio.get_running_loop()
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, result_or_coro)
                    return future.result()
            except RuntimeError:
                return asyncio.run(result_or_coro)
        return result_or_coro

    def execute_contract(self, name: str, args: Optional[Dict] = None, context: Optional[Dict] = None) -> Dict[str, Any]:
        ctx = self._ensure_trace_id(context)
        trace_id = ctx.get('trace_id')
        if args is None:
            args_dict: Dict[str, Any] = {}
        elif isinstance(args, dict):
            args_dict = args
        else:
            return {
                'success': False,
                'output': '',
                'error': 'Invalid args: expected dict',
                'error_code': 1001,
                'data': {'raw': {'args_type': str(type(args))}},
                'meta': {
                    'trace_id': trace_id,
                    'duration_ms': 0,
                    'cached': False,
                    'command': name,
                }
            }
        start_time = time.time()

        if name not in self.commands:
            return {
                'success': False,
                'output': '',
                'error': f'Command {name} not found',
                'error_code': 3001,
                'data': {'raw': None},
                'meta': {
                    'trace_id': trace_id,
                    'duration_ms': int((time.time() - start_time) * 1000),
                    'cached': False,
                    'command': name,
                }
            }

        if self.permissions.needs_confirmation(name):
            if not ctx.get('confirmed', False):
                return {
                    'success': False,
                    'output': '',
                    'error': f'Command {name} requires confirmation',
                    'error_code': 2003,
                    'data': {'raw': None},
                    'meta': {
                        'trace_id': trace_id,
                        'duration_ms': int((time.time() - start_time) * 1000),
                        'cached': False,
                        'command': name,
                        'needs_confirmation': True,
                        'risk': 'DANGEROUS',
                    }
                }

        # Week 21 Day 4: 使用升级后的 cache.get() 返回元信息
        cached_raw, cache_meta = self.cache.get(name, args=args_dict, context=ctx)
        cached = cached_raw is not None

        try:
            if cached:
                raw = cached_raw
            else:
                handler = self.commands[name]
                raw_or_coro = self._invoke_handler(handler, args_dict, ctx)
                raw = self._run_maybe_async(raw_or_coro)
                self.cache.set(name, raw, args=args_dict, context=ctx)

            duration_ms = int((time.time() - start_time) * 1000)
            success, inferred_error = self._infer_success_error(raw)
            output = self._extract_output(raw)
            error = None if success else (inferred_error or output or 'Unknown error')
            error_code = None
            if isinstance(raw, dict) and isinstance(raw.get('error_code'), int):
                error_code = raw.get('error_code')
            if not success and error_code is None:
                error_code = 4001

            # Week 21 Day 2: 写入 category 和 risk 到 meta
            category = self.permissions.get_category(name)
            risk_level = self.permissions.get_risk_level(name)

            # Week 21 Day 5: 记录命令性能到基线（必须在 return 之前）
            self.baseline.record_command_performance(
                command_name=name,
                duration_ms=duration_ms,
                success=success,
                cache_hit=cache_meta.get('cache_hit', False)
            )

            return {
                'success': success,
                'output': output if output is not None else '',
                'error': error,
                'error_code': error_code,
                'data': {'raw': raw},
                'meta': {
                    'trace_id': trace_id,
                    'duration_ms': duration_ms,
                    'cached': cached,
                    'command': name,
                    'category': category,  # Week 21 Day 2 新增
                    'risk': risk_level.name,  # Week 21 Day 2 新增
                    # Week 21 Day 4 新增：缓存元信息
                    'cache_hit': cache_meta.get('cache_hit', False),
                    'cache_age_ms': cache_meta.get('cache_age_ms'),
                    'cache_ttl_ms': cache_meta.get('cache_ttl_ms'),
                    'cache_enabled': cache_meta.get('cache_enabled', False),
                }
            }
        except TimeoutError as e:
            return {
                'success': False,
                'output': '',
                'error': str(e),
                'error_code': 4002,
                'data': {'raw': None},
                'meta': {
                    'trace_id': trace_id,
                    'duration_ms': int((time.time() - start_time) * 1000),
                    'cached': False,
                    'command': name,
                }
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e),
                'error_code': 4001,
                'data': {'raw': None},
                'meta': {
                    'trace_id': trace_id,
                    'duration_ms': int((time.time() - start_time) * 1000),
                    'cached': False,
                    'command': name,
                }
            }

    def execute(self, name: str, *args, **kwargs) -> Dict:
        """
        Execute a command through the aggregator with security and logging.
        
        已迁移到 Contract v1：内部调用 execute_contract()，
        然后从 Contract 提取 StandardizedResponse 保持向后兼容。
        
        这样可以避免系统里长期"两套返回结构并行"，
        Contract v1 成为唯一真实来源。
        """
        # 转换参数格式
        args_dict = kwargs.get('args', {})
        context = kwargs.get('context', {})
        
        # 如果有位置参数，合并到 args
        if args:
            if not isinstance(args_dict, dict):
                args_dict = {}
            for i, arg in enumerate(args):
                args_dict[f'arg_{i}'] = arg
        
        # 调用新的 Contract v1 接口（唯一真实来源）
        contract = self.execute_contract(name, args=args_dict, context=context)
        
        # 从 Contract v1 提取 StandardizedResponse（向后兼容旧调用方）
        response = self._contract_to_response(contract, name)
        
        return response

    def _contract_to_response(self, contract: Dict, command_name: str) -> Dict:
        """
        从 Contract v1 转换为 StandardizedResponse 格式（向后兼容）
        
        确保历史 patch/脚本 仍能正常工作，
        同时新代码可以通过 metadata 获取 trace_id 和 error_code。
        """
        success = contract.get('success', False)
        error = contract.get('error')
        error_code = contract.get('error_code')
        meta = contract.get('meta', {})
        
        # 构建 response
        intent = 'success' if success else 'error'
        level = self.registry_metadata.get(command_name, {}).get('level', 1)
        result = contract.get('data', {}).get('raw')
        
        # 构建错误列表
        errors = []
        if error:
            errors.append(error)
            if error_code:
                errors.append(f"[error_code:{error_code}]")
        
        # 构建元数据（包含 trace_id 和 error_code，供新代码使用）
        metadata = {
            'duration': meta.get('duration_ms', 0) / 1000,
            'cached': meta.get('cached', False),
            'trace_id': meta.get('trace_id'),
            'command': command_name,
            'error_code': error_code
        }
        
        response = self.response_builder.create(
            intent=intent,
            level=level,
            tools_used=[command_name],
            result=result,
            metadata=metadata,
            errors=errors if errors else None
        )
        
        return response

    def execute_command(self, command_name: str, args: Optional[Dict] = None, context: Optional[Dict] = None) -> Dict:
        """Execute a command (compatibility with legacy patches)."""
        return self.execute_contract(command_name, args=args, context=context)

    def get_all_commands(self) -> List[str]:
        return list(self.commands.keys())
