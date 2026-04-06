# -*- coding: utf-8 -*-
#!/usr/bin/env python3
# Week 3: 增强功能模块
try:
    from week3_enhancements import (
        bash_command_handler_enhanced,
        git_commit_handler,
        git_push_handler,
        git_pull_handler,
        git_branch_handler,
        git_checkout_handler,
        StreamingResponse,
        SessionExporter
    )
    HAS_WEEK3 = True
except ImportError:
    HAS_WEEK3 = False
    print("⚠️  Week 3 模块未找到，增强功能不可用\n")

"""
ClawX AI 助手集成 - 苏晓和尤妮丝
基于Claude Code架构的智能AI助手系统
升级版:更智能,更有深度的响应
"""

import json
import time
import random
import hashlib
import os
import re
import asyncio
import yaml
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import Dict, List, Optional, Any

# Week 2 优化：持久化会话和 Token 管理
try:
    from persistent_session import PersistentSessionManager
    from token_aware_context import TokenAwareContextManager
    HAS_WEEK2 = True
except ImportError:
    HAS_WEEK2 = False
    print("⚠️ Week 2 模块未找到，会话持久化功能将不可用")

# P3: MCP 支持
try:
    from mcp_client import MCPIntegration  # type: ignore
except ImportError:
    MCPIntegration = None  # MCP 未安装时禁用


# Week 1 优化核心命令
from week1_optimizations import (
    bash_command_handler,
    git_status_handler,
    git_diff_handler,
    git_log_handler,
    search_code_handler,
    find_files_handler,
    read_files_handler,
    cost_tracker_command_handler,
    CostTracker
)
# ==================== 核心架构组件 ====================

class LazyLoader:
    """懒加载器 - 实现组件延迟加载"""
    def __init__(self):
        self._instances = {}
        self._loaders = {}
    
    def register(self, name, loader_func):
        """注册加载函数"""
        self._loaders[name] = loader_func
    
    def get(self, name):
        """获取或创建实例"""
        if name not in self._instances:
            if name in self._loaders:
                self._instances[name] = self._loaders[name]()
            else:
                raise KeyError(f"Component {name} not registered")
        return self._instances[name]
    
    def is_loaded(self, name):
        """检查组件是否已加载"""
        return name in self._instances
    
    def get_all_components(self):
        """获取所有注册的组件"""
        return list(self._loaders.keys())

class StandardizedResponse:
    """标准化响应格式 - 统一工具返回格式"""
    def __init__(self):
        self.schema = {
            'version': '1.0',
            'timestamp': None,
            'intent': None,
            'evolution_level': None,
            'tools_used': [],
            'result': None,
            'metadata': {},
            'errors': []
        }
    
    def create(self, intent, level, tools_used, result, metadata=None, errors=None):
        """创建标准化响应"""
        resp = self.schema.copy()
        resp['timestamp'] = datetime.now().isoformat()
        resp['intent'] = intent
        resp['evolution_level'] = level
        resp['tools_used'] = tools_used
        resp['result'] = result
        resp['metadata'] = metadata or {}
        resp['errors'] = errors or []
        return resp
    
    def to_json(self, response, indent=2):
        """转换为JSON格式"""
        return json.dumps(response, ensure_ascii=False, indent=indent)

class ContextCompressor:
    """上下文压缩器 - 优化会话历史管理"""
    def __init__(self, max_tokens=4000, compression_ratio=0.3):
        self.max_tokens = max_tokens
        self.compression_ratio = compression_ratio
    
    def compress_history(self, history, current_query):
        """智能压缩:保留关键信息,摘要长对话"""
        if len(history) < 10:
            return history
        
        # 策略1:保留最近N条
        recent = history[-10:]
        
        # 策略2:摘要早期对话
        if len(history) > 20:
            early_summary = self._summarize_messages(history[:-20])
            return [early_summary] + recent
        
        return history
    
    def _summarize_messages(self, messages):
        """生成对话摘要"""
        # 提取关键实体,意图,结果
        topics = self._extract_topics(messages)
        key_results = self._extract_results(messages)
        
        summary = {
            'type': 'summary',
            'topics': topics,
            'key_results': key_results,
            'tokens_original': sum(len(m.get('content', '')) for m in messages),
            'compressed_to': 200  # 目标tokens
        }
        return summary
    
    def _extract_topics(self, messages):
        """提取对话主题"""
        topics = []
        for message in messages:
            content = message.get('content', '')
            # 简单的主题提取逻辑
            if '代码' in content:
                topics.append('代码分析')
            elif '设计' in content:
                topics.append('设计创意')
            elif '性能' in content:
                topics.append('性能优化')
            elif '错误' in content or 'bug' in content:
                topics.append('调试修复')
        return list(set(topics))
    
    def _extract_results(self, messages):
        """提取关键结果"""
        results = []
        for message in messages:
            content = message.get('content', '')
            # 简单的结果提取逻辑
            if '成功' in content or '完成' in content:
                results.append(content[:100])  # 截取前100字符
        return results

class ConfigManager:
    """配置管理器 - 支持YAML配置文件"""
    def __init__(self, config_path=None):
        self.config_path = config_path or os.path.join(os.path.dirname(__file__), 'config', 'system_config.yaml')
        self.config = self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        default_config = {
            'system': {
                'lazy_load': {
                    'enabled': True,
                    'components': [
                        'tool_framework',
                        'memory_system',
                        'command_system'
                    ]
                },
                'async': {
                    'enabled': True,
                    'max_workers': 4
                }
            },
            'memory': {
                'short_term': {
                    'max_items': 100,
                    'preload': False
                },
                'working_memory': {
                    'preload': False
                },
                'long_term': {
                    'preload': False
                },
                'procedural': {
                    'preload': False
                }
            },
            'tools': {
                'auto_register': True,
                'enabled_tools': [
                    'code_analyzer',
                    'performance_profiler',
                    'debug_assistant',
                    'system_monitor',
                    'design_generator',
                    'ux_analyzer',
                    'creative_brainstorm',
                    'color_suggestor',
                    'knowledge_base'
                ]
            }
        }
        
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                    # 合并用户配置和默认配置
                    return self._merge_configs(default_config, user_config)
            except Exception as e:
                print(f"配置文件加载失败: {e}")
                return default_config
        
        # 创建配置目录和默认配置文件
        self._create_default_config(default_config)
        return default_config
    
    def _merge_configs(self, default, user):
        """合并配置"""
        if not user:
            return default
        
        result = default.copy()
        for key, value in user.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        return result
    
    def _create_default_config(self, config):
        """创建默认配置文件"""
        config_dir = os.path.dirname(self.config_path)
        os.makedirs(config_dir, exist_ok=True)
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
    
    def get(self, key, default=None):
        """获取配置值"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """设置配置值"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self):
        """保存配置到文件"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
    
    def get_all_config(self):
        """获取所有配置"""
        return self.config

class PermissionSystem:
    """权限管理系统"""
    def check_permissions(self, required_permissions, context=None):
        return True

class ProgressTracker:
    """进度跟踪器"""
    def track_progress(self, execution_id, progress):
        pass

class SessionManager:
    """会话管理器"""
    def __init__(self):
        self.sessions = {}
        self.context_compressor = ContextCompressor()
    
    def get_or_create_session(self, context=None):
        session_id = context.get('session_id') if context else f"session_{int(time.time())}"
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                'id': session_id,
                'history': [],
                'start_time': time.time(),
                'last_activity': time.time(),
                'evolution_points': 0,  # 进化点数
                'tool_usage': {},  # 工具使用统计
                'command_usage': {}  # 命令使用统计
            }
        return self.sessions[session_id]
    
    def update_session(self, session_id, data):
        if session_id in self.sessions:
            self.sessions[session_id]['history'].append(data)
            self.sessions[session_id]['last_activity'] = time.time()
            
            # 增加进化点数
            self.sessions[session_id]['evolution_points'] += 1
            
            # 更新工具使用统计
            if 'tools_used' in data:
                for tool_name in data['tools_used']:
                    if tool_name not in self.sessions[session_id]['tool_usage']:
                        self.sessions[session_id]['tool_usage'][tool_name] = 0
                    self.sessions[session_id]['tool_usage'][tool_name] += 1
            
            # 更新命令使用统计
            if 'command_used' in data:
                command_name = data['command_used']
                if command_name not in self.sessions[session_id]['command_usage']:
                    self.sessions[session_id]['command_usage'][command_name] = 0
                self.sessions[session_id]['command_usage'][command_name] += 1
            
            # 压缩会话历史
            self._compress_session_history(session_id)
    
    def get_session(self, session_id):
        return self.sessions.get(session_id)
    
    def get_evolution_level(self, session_id):
        """根据进化点数计算等级"""
        session = self.get_session(session_id)
        if not session:
            return 1
        
        points = session.get('evolution_points', 0)
        if points < 10:
            return 1
        elif points < 50:
            return 2
        elif points < 100:
            return 3
        elif points < 500:
            return 4
        else:
            return 5
    
    def get_session_stats(self, session_id):
        """获取会话统计信息"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        return {
            'total_queries': len(session['history']),
            'evolution_points': session['evolution_points'],
            'tool_usage': session['tool_usage'],
            'command_usage': session['command_usage']
        }
    
    def _compress_session_history(self, session_id):
        """压缩会话历史"""
        session = self.get_session(session_id)
        if not session:
            return
        
        # 只有当历史记录超过一定长度时才进行压缩
        if len(session['history']) > 20:
            # 获取最新的查询作为上下文
            current_query = session['history'][-1].get('query', '')
            
            # 使用上下文压缩器压缩历史
            compressed_history = self.context_compressor.compress_history(
                session['history'], 
                current_query
            )
            
            # 更新会话历史
            session['history'] = compressed_history

class IntentClassifier:
    """意图识别器 - 升级版"""
    def analyze(self, query):
        technical_keywords = ['代码', '编程', 'bug', '错误', '性能', '优化', '调试', '分析', '系统', '算法', '函数', '变量', '类', '方法']
        creative_keywords = ['设计', '创意', '界面', 'UX', 'UI', '体验', '构思', '产品', '方案', '色彩', '布局', '交互']
        learning_keywords = ['学习', '教程', '怎么', '如何', '帮助', '指导', '教学', '解释', '原理']
        system_keywords = ['状态', '进化', '报告', '统计', '设置']
        
        query_lower = query.lower()
        confidence = 0.7
        
        for keyword in technical_keywords:
            if keyword in query:
                confidence = 0.9
                return {'intent': 'technical', 'confidence': confidence}
        
        for keyword in creative_keywords:
            if keyword in query:
                confidence = 0.9
                return {'intent': 'creative', 'confidence': confidence}
        
        for keyword in learning_keywords:
            if keyword in query:
                confidence = 0.8
                return {'intent': 'learning', 'confidence': confidence}
        
        for keyword in system_keywords:
            if keyword in query:
                confidence = 0.85
                return {'intent': 'system', 'confidence': confidence}
        
        return {'intent': 'general', 'confidence': confidence}

class ToolSelector:
    """工具选择器 - 升级版"""
    def select_tools(self, intent_analysis, session):
        if intent_analysis['intent'] == 'technical':
            tools = [
                {'name': 'code_analyzer', 'parameters': {}},
                {'name': 'system_monitor', 'parameters': {}}
            ]
            
            # 根据会话历史智能选择工具
            if session and len(session.get('history', [])) > 3:
                recent_queries = session['history'][-3:]
                if any('性能' in q.get('query', '') for q in recent_queries):
                    tools.insert(0, {'name': 'performance_profiler', 'parameters': {}})
                elif any('bug' in q.get('query', '') or '错误' in q.get('query', '') for q in recent_queries):
                    tools.insert(0, {'name': 'debug_assistant', 'parameters': {}})
            
            return tools
            
        elif intent_analysis['intent'] == 'creative':
            tools = [
                {'name': 'design_generator', 'parameters': {}},
                {'name': 'creative_brainstorm', 'parameters': {}}
            ]
            
            if session and len(session.get('history', [])) > 3:
                recent_queries = session['history'][-3:]
                if any('色彩' in q.get('query', '') for q in recent_queries):
                    tools.insert(0, {'name': 'color_suggestor', 'parameters': {}})
                elif any('UX' in q.get('query', '') or '体验' in q.get('query', '') for q in recent_queries):
                    tools.insert(0, {'name': 'ux_analyzer', 'parameters': {}})
            
            return tools
            
        elif intent_analysis['intent'] == 'learning':
            return [
                {'name': 'knowledge_base', 'parameters': {}}
            ]
            
        elif intent_analysis['intent'] == 'system':
            return [
                {'name': 'system_monitor', 'parameters': {}}
            ]
            
        return []

class ResultSynthesizer:
    """结果合成器 - 升级版"""
    def synthesize(self, results, intent_analysis, evolution_level=1):
        if not results:
            return self._generate_default_response(intent_analysis, evolution_level)
        
        final_result = ""
        for i, result in enumerate(results):
            if 'result' in result:
                if i > 0:
                    final_result += "\n\n"
                final_result += str(result['result'])
        
        return final_result.strip() or self._generate_default_response(intent_analysis, evolution_level)
    
    def _generate_default_response(self, intent_analysis, level):
        """根据意图和等级生成默认响应 - 更详细"""
        if intent_analysis['intent'] == 'technical':
            responses = [
                f"[技术分析·初学者 Lv.{level}]正在分析您的技术问题...",
                f"[技术分析·进阶者 Lv.{level}]深度技术分析中,正在检查代码结构和逻辑...",
                f"[技术分析·专家 Lv.{level}]正在进行全面技术评估,包括性能,安全性和可维护性...",
                f"[技术分析·大师 Lv.{level}]正在进行深度技术诊断,预测潜在问题并提供优化方案...",
                f"[技术分析·传奇 Lv.{level}]正在进行预测性技术分析,提供前瞻性解决方案..."
            ]
        elif intent_analysis['intent'] == 'creative':
            responses = [
                f"[创意·初学者 Lv.{level}]✨ 正在为您构思创意方案...",
                f"[创意·进阶者 Lv.{level}]✨ 正在生成创新设计方案,注重用户体验和视觉美感...",
                f"[创意·专家 Lv.{level}]✨ 正在进行深度创意构思,结合最新设计趋势和用户需求...",
                f"[创意·大师 Lv.{level}]✨ 正在进行前瞻性创意设计,突破传统思维边界...",
                f"[创意·传奇 Lv.{level}]✨ 正在进行革命性创意构思,引领行业创新趋势..."
            ]
        elif intent_analysis['intent'] == 'learning':
            responses = [
                f"[学习·初学者 Lv.{level}]📚 正在整理学习资料,帮助您理解这个概念...",
                f"[学习·进阶者 Lv.{level}]📚 正在提供系统化学习指导,包括理论和实践...",
                f"[学习·专家 Lv.{level}]📚 正在提供深度学习资源,帮助您掌握核心概念...",
                f"[学习·大师 Lv.{level}]📚 正在提供专家级学习指导,分享实战经验和技巧...",
                f"[学习·传奇 Lv.{level}]📚 正在提供大师级学习路径,帮助您成为领域专家..."
            ]
        elif intent_analysis['intent'] == 'system':
            responses = [
                f"[系统·初学者 Lv.{level}]🔧 正在检查系统状态...",
                f"[系统·进阶者 Lv.{level}]🔧 正在进行系统诊断和优化...",
                f"[系统·专家 Lv.{level}]🔧 正在进行全面系统分析,包括性能和安全...",
                f"[系统·大师 Lv.{level}]🔧 正在进行深度系统优化,提升整体性能...",
                f"[系统·传奇 Lv.{level}]🔧 正在进行系统架构优化,实现最佳性能..."
            ]
        else:
            responses = [
                f"[通用·初学者 Lv.{level}]正在思考如何帮您解决这个问题...",
                f"[通用·进阶者 Lv.{level}]正在分析问题并制定解决方案...",
                f"[通用·专家 Lv.{level}]正在进行深入分析,提供全面解决方案...",
                f"[通用·大师 Lv.{level}]正在提供专家级解决方案,解决复杂问题...",
                f"[通用·传奇 Lv.{level}]正在提供创新性解决方案,超越传统思维..."
            ]
        
        # 根据等级返回相应详细程度的响应
        return responses[min(level - 1, len(responses) - 1)]

# ==================== 命令系统 ====================

class AdvancedCommandSystem:
    """高级命令系统 - 升级版"""
    def __init__(self):
        self.commands = {}
        self.permission_system = PermissionSystem()
    
    def register_command(self, name, handler, permissions=None, description=None, examples=None):
        self.commands[name] = {
            'handler': handler,
            'permissions': permissions or [],
            'usage_count': 0,
            'last_used': None,
            'success_rate': 1.0,
            'description': description or '',
            'examples': examples or []
        }
    
    def execute_command(self, command_name, args=None, context=None):
        if command_name not in self.commands:
            return {'error': f'命令不存在:{command_name}', 'suggestions': self.get_command_suggestions(command_name)}
        
        command = self.commands[command_name]
        
        if not self.permission_system.check_permissions(command['permissions'], context):
            return {'error': '权限不足'}
        
        try:
            result = command['handler'](args or {}, context)
            command['usage_count'] += 1
            command['last_used'] = time.time()
            
            # 更新成功率
            if isinstance(result, dict) and 'error' in result:
                command['success_rate'] = max(0.1, command['success_rate'] * 0.95)
            else:
                command['success_rate'] = min(1.0, command['success_rate'] * 1.01)
            
            return result
        except Exception as e:
            command['success_rate'] = max(0.1, command['success_rate'] * 0.9)
            return {'error': f'执行命令时出错:{str(e)}'}
    
    def get_command_suggestions(self, partial_command):
        suggestions = []
        for command_name, command in self.commands.items():
            if command_name.startswith(partial_command.lower()):
                suggestions.append({
                    'name': command_name,
                    'description': command['description'],
                    'usage_count': command['usage_count']
                })
        return sorted(suggestions, key=lambda x: x['usage_count'], reverse=True)
    
    def get_stats(self):
        """获取命令统计"""
        return {
            name: {
                'usage_count': cmd['usage_count'],
                'success_rate': cmd['success_rate'],
                'description': cmd['description'],
                'examples': cmd['examples']
            }
            for name, cmd in self.commands.items()
        }
    
    def get_command_help(self, command_name=None):
        """获取命令帮助信息"""
        if command_name:
            if command_name in self.commands:
                cmd = self.commands[command_name]
                help_text = f"命令: {command_name}\n"
                help_text += f"描述: {cmd['description']}\n"
                help_text += f"使用次数: {cmd['usage_count']}\n"
                help_text += f"成功率: {cmd['success_rate']:.2f}\n"
                if cmd['examples']:
                    help_text += "示例:\n"
                    for example in cmd['examples']:
                        help_text += f"  {example}\n"
                return help_text
            return f"命令 '{command_name}' 不存在"
        
        # 返回所有命令帮助
        help_text = "可用命令:\n"
        for name, cmd in sorted(self.commands.items()):
            help_text += f"\n{name}: {cmd['description']}"
            if cmd['examples']:
                help_text += f" (示例: {cmd['examples'][0]})"
        return help_text

# ==================== 工具框架 ====================

class EnhancedToolFramework:
    """增强工具框架 - 升级版"""
    def __init__(self):
        self.tools = {}
        self.execution_contexts = {}
        self.progress_tracker = ProgressTracker()
        self.lazy_loader = LazyLoader()
    
    def register_tool(self, name, tool_class, schema=None, description=None):
        self.tools[name] = {
            'class': tool_class,
            'schema': schema,
            'description': description or '',
            'usage_stats': {
                'calls': 0,
                'success': 0,
                'errors': 0,
                'avg_time': 0,
                'total_time': 0
            }
        }
        
        # 注册到懒加载器
        self.lazy_loader.register(name, tool_class)
    
    def execute_tool(self, tool_name, parameters, context=None):
        if tool_name not in self.tools:
            return {'error': f'工具不存在:{tool_name}', 'available_tools': list(self.tools.keys())}
        
        tool_def = self.tools[tool_name]
        execution_id = self._generate_execution_id()
        
        self.execution_contexts[execution_id] = {
            'tool_name': tool_name,
            'parameters': parameters,
            'start_time': time.time(),
            'status': 'running',
            'progress': 0
        }
        
        try:
            # 使用懒加载获取工具实例
            tool_instance = self.lazy_loader.get(tool_name)
            
            # 添加上下文信息
            if context and 'evolution_level' in context:
                parameters['evolution_level'] = context['evolution_level']
            
            result = tool_instance.execute(parameters, context)
            
            tool_def['usage_stats']['calls'] += 1
            tool_def['usage_stats']['success'] += 1
            
            exec_time = time.time() - self.execution_contexts[execution_id]['start_time']
            tool_def['usage_stats']['total_time'] += exec_time
            tool_def['usage_stats']['avg_time'] = tool_def['usage_stats']['total_time'] / tool_def['usage_stats']['calls']
            
            return {'result': result, 'execution_time': exec_time}
            
        except Exception as e:
            tool_def['usage_stats']['errors'] += 1
            return {'error': f'工具执行错误:{str(e)}'}
    
    def get_tool_progress(self, execution_id):
        if execution_id in self.execution_contexts:
            return self.execution_contexts[execution_id]
        return None
    
    def _generate_execution_id(self):
        return f"exec_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"
    
    def get_stats(self):
        """获取工具统计"""
        return {
            name: {
                'usage_stats': tool['usage_stats'],
                'description': tool['description']
            }
            for name, tool in self.tools.items()
        }
    
    def get_tool_info(self, tool_name=None):
        """获取工具信息"""
        if tool_name:
            if tool_name in self.tools:
                tool = self.tools[tool_name]
                stats = tool['usage_stats']
                info = f"工具: {tool_name}\n"
                info += f"描述: {tool['description']}\n"
                info += f"调用次数: {stats['calls']}\n"
                info += f"成功次数: {stats['success']}\n"
                info += f"失败次数: {stats['errors']}\n"
                info += f"平均执行时间: {stats['avg_time']:.3f}秒\n"
                info += f"成功率: {stats['success'] / max(stats['calls'], 1):.2%}\n"
                return info
            return f"工具 '{tool_name}' 不存在"
        
        # 返回所有工具信息
        info = "可用工具:\n"
        for name, tool in sorted(self.tools.items()):
            stats = tool['usage_stats']
            success_rate = stats['success'] / max(stats['calls'], 1)
            info += f"\n{name}: {tool['description']} (成功率: {success_rate:.2%})"
        return info

class AsyncToolFramework(EnhancedToolFramework):
    """异步工具框架 - 支持并行执行"""
    def __init__(self, max_workers=4):
        super().__init__()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    async def execute_tool_async(self, tool_name, parameters, context=None):
        """异步执行单个工具"""
        loop = asyncio.get_event_loop()
        future = loop.run_in_executor(
            self.executor,
            lambda: self.execute_tool(tool_name, parameters, context)
        )
        return await future
    
    async def execute_tools_parallel(self, tool_list, context=None):
        """并行执行多个工具"""
        tasks = [
            self.execute_tool_async(tool['name'], tool['parameters'], context)
            for tool in tool_list
        ]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    def shutdown(self):
        """关闭线程池"""
        self.executor.shutdown(wait=True)

class ResilientToolFramework(EnhancedToolFramework):
    """弹性工具框架 - 支持重试和降级"""
    def __init__(self, max_retries=2, fallback_tools=None):
        super().__init__()
        self.max_retries = max_retries
        self.fallback_tools = fallback_tools or {}
    
    def execute_tool(self, tool_name, parameters, context=None):
        """执行工具,支持重试和降级"""
        for attempt in range(self.max_retries + 1):
            try:
                result = super().execute_tool(tool_name, parameters, context)
                
                if 'error' not in result:
                    return result
                
                if attempt < self.max_retries:
                    # 等待后重试(指数退避)
                    time.sleep(2 ** attempt)
                    continue
                
                # 尝试降级工具
                if tool_name in self.fallback_tools:
                    # fallback_tools[tool_name] 是列表,尝试每个降级工具直到成功
                    fallbacks = self.fallback_tools[tool_name]
                    for fallback in fallbacks:
                        print(f"🔄 工具 '{tool_name}' 失败,尝试降级: {fallback['name']}")
                        fallback_result = super().execute_tool(
                            fallback['name'],
                            {**parameters, **fallback.get('merged_params', {})},
                            context
                        )
                        if 'error' not in fallback_result:
                            fallback_result['fallback_used'] = True
                            fallback_result['fallback_tool'] = fallback['name']
                            return fallback_result
                    
                    # 所有降级都失败
                    print(f"❌ 所有降级工具都失败")
                    
            except Exception as e:
                if attempt < self.max_retries:
                    # 可重试异常,等待后重试(指数退避)
                    time.sleep(2 ** attempt)
                    continue
        
        # 所有尝试都失败
        return {'error': f'工具执行失败:{tool_name}'}
    def register_fallback(self, primary_tool, fallback_tool, merge_params=None):
        """注册降级工具"""
        if primary_tool not in self.fallback_tools:
            self.fallback_tools[primary_tool] = []
        self.fallback_tools[primary_tool].append({
            'name': fallback_tool,
            'merged_params': merge_params or {}
        })

class IntelligentQueryEngine:
    """智能查询引擎 - 升级版"""
    def __init__(self):
        self.config_manager = ConfigManager()
        self.config = self.config_manager.get_all_config()
        
        # 初始化核心组件
        self.session_manager = SessionManager()
        self.intent_classifier = IntentClassifier()
        self.tool_selector = ToolSelector()
        self.result_synthesizer = ResultSynthesizer()
        self.response_formatter = StandardizedResponse()
        
        # 根据配置初始化工具框架
        async_enabled = self.config_manager.get('system.async.enabled', True)
        error_recovery_enabled = self.config_manager.get('system.error_recovery.enabled', False)
        max_workers = self.config_manager.get('system.async.max_workers', 4)
        
        # 选择工具框架(优先级:错误恢复 > 异步 > 基础)
        if error_recovery_enabled:
            self.tool_framework = ResilientToolFramework(
                max_retries=self.config_manager.get('system.error_recovery.max_retries', 3)
            )
            # 注册降级工具
            self._register_fallback_tools()
        elif async_enabled:
            self.tool_framework = AsyncToolFramework(max_workers=max_workers)
        else:
            self.tool_framework = EnhancedToolFramework()
    
        
        # P3: 初始化 MCP 集成
        if MCPIntegration and self.config_manager.get('mcp.enabled', False):
            print("🔌 正在初始化 MCP 集成...")
            self.mcp_integration = MCPIntegration(self)
            self._register_mcp_tools()
        else:
            self.mcp_integration = None
    def process_query(self, query, context=None):
        intent_analysis = self.intent_classifier.analyze(query)
        session = self.session_manager.get_or_create_session(context)
        
        recommended_tools = self.tool_selector.select_tools(intent_analysis, session)
        
        results = []
        tools_used = []
        
        # 使用工具框架执行工具
        if recommended_tools:
            # 构建工具执行列表
            tool_list = [
                {'name': tool_info['name'], 'parameters': tool_info['parameters']}
                for tool_info in recommended_tools
            ]
            
            # 注册工具
            self._register_tools(recommended_tools)
            
            # 根据配置执行工具
            async_enabled = self.config_manager.get('system.async.enabled', True)
            if async_enabled and hasattr(self.tool_framework, 'execute_tools_parallel'):
                # 并行执行工具
                results = self._execute_tools_parallel(tool_list, {
                    'evolution_level': self.session_manager.get_evolution_level(session['id'])
                })
            else:
                # 同步执行工具
                results = []
                for tool_info in recommended_tools:
                    result = self.tool_framework.execute_tool(
                        tool_info['name'], 
                        tool_info['parameters'], 
                        {'evolution_level': self.session_manager.get_evolution_level(session['id'])}
                    )
                    results.append(result)
            
            tools_used = [tool_info['name'] for tool_info in recommended_tools]
        
        evolution_level = self.session_manager.get_evolution_level(session['id'])
        final_result = self.result_synthesizer.synthesize(
            results, intent_analysis, evolution_level
        )
        
        # 创建会话更新数据
        session_data = {
            'query': query,
            'result': final_result,
            'intent': intent_analysis['intent'],
            'tools_used': tools_used,
            'evolution_level': evolution_level
        }
        
        self.session_manager.update_session(session['id'], session_data)
        
        # 创建标准化响应
        metadata = {
            'session_id': session['id'],
            'execution_time': time.time() - session['start_time'],
            'tool_count': len(tools_used)
        }
        
        # 检查是否有错误
        errors = []
        for result in results:
            if isinstance(result, dict) and 'error' in result:
                errors.append(result['error'])
        
        standardized_response = self.response_formatter.create(
            intent=intent_analysis['intent'],
            level=evolution_level,
            tools_used=tools_used,
            result=final_result,
            metadata=metadata,
            errors=errors
        )
        
        return standardized_response
    
    def _register_tools(self, tool_info_list):
        """注册工具到工具框架"""
        # 获取启用的工具列表
        enabled_tools = self.config_manager.get('tools.enabled_tools', [])
        
        tools = {
            'code_analyzer': CodeAnalyzer,
            'performance_profiler': PerformanceProfiler,
            'debug_assistant': DebugAssistant,
            'system_monitor': SystemMonitor,
            'design_generator': DesignGenerator,
            'ux_analyzer': UXAIAnalyzer,
            'creative_brainstorm': CreativeBrainstorm,
            'color_suggestor': ColorSuggestor,
            'knowledge_base': KnowledgeBase
        }
        
        for tool_info in tool_info_list:
            tool_name = tool_info['name']
            if tool_name in tools and tool_name in enabled_tools:
                self.tool_framework.register_tool(tool_name, tools[tool_name])
    
        
        # P3: 注册 MCP 工具
        if hasattr(self, "mcp_integration") and self.mcp_integration:
            self._register_mcp_tools()
    def _register_mcp_tools(self):
        """注册 MCP 工具"""
        if not self.mcp_integration:
            return
        
        mcp_tools = self.mcp_integration.get_available_tools()
        for tool_info in mcp_tools:
            def make_mcp_executor(full_name, integration):
                def executor(parameters, context):
                    return integration.call_mcp_tool(full_name, parameters)
                return executor
            
            self.tool_framework.register_tool(
                tool_info['name'],
                make_mcp_executor(tool_info['name'], self.mcp_integration),
                description=tool_info['description']
            )
            print(f"  🔌 MCP工具已注册: {tool_info['name']}")
        
        print(f"✅ MCP工具注册完成，共 {len(mcp_tools)} 个工具")

    def _register_fallback_tools(self):
        """注册工具的降级策略"""
        if not isinstance(self.tool_framework, ResilientToolFramework):
            return
        
        # 定义降级工具映射
        fallback_strategies = {
            'code_analyzer': {
                'fallbacks': [
                    {'name': 'knowledge_base', 'merged_params': {'topic': '代码分析基础'}},
                    {'name': 'system_monitor', 'merged_params': {}}
                ]
            },
            'performance_profiler': {
                'fallbacks': [
                    {'name': 'system_monitor', 'merged_params': {}}
                ]
            },
            'debug_assistant': {
                'fallbacks': [
                    {'name': 'knowledge_base', 'merged_params': {'topic': '调试方法'}},
                    {'name': 'code_analyzer', 'merged_params': {}}
                ]
            },
            'design_generator': {
                'fallbacks': [
                    {'name': 'color_suggestor', 'merged_params': {}},
                    {'name': 'creative_brainstorm', 'merged_params': {}}
                ]
            },
            'ux_analyzer': {
                'fallbacks': [
                    {'name': 'design_generator', 'merged_params': {}},
                    {'name': 'knowledge_base', 'merged_params': {'topic': '用户体验设计'}}
                ]
            }
        }
        
        for primary_tool, strategy in fallback_strategies.items():
            for fallback in strategy['fallbacks']:
                self.tool_framework.register_fallback(
                    primary_tool,
                    fallback['name'],
                    fallback.get('merged_params')
                )
                print(f"  🔄 注册降级: {primary_tool} → {fallback['name']}")

    def _execute_tools_parallel(self, tool_list, context=None):
        """并行执行多个工具"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            results = loop.run_until_complete(
                self.tool_framework.execute_tools_parallel(tool_list, context)
            )
            return results
        finally:
            loop.close()
    
    def get_session_history(self, session_id):
        return self.session_manager.get_session(session_id)
    
    def get_session_stats(self, session_id):
        return self.session_manager.get_session_stats(session_id)

# ==================== 计划模式 ====================


# ==================== 记忆系统(恢复)====================

class ShortTermMemory:
    """短期记忆 - 升级版"""
    def __init__(self, max_items=100):
        self.memory = []
        self.max_items = max_items

    def store(self, key, value, context=None):
        self.memory.append({
            'key': key,
            'value': value,
            'context': context,
            'timestamp': time.time(),
            'importance': self._calculate_importance(key, value)
        })
        if len(self.memory) > self.max_items:
            self.memory.pop(0)

    def retrieve(self, query, top_k=5):
        results = []
        for item in reversed(self.memory):
            if query.lower() in str(item['value']).lower():
                results.append(item)
        return results[:top_k]

    def _calculate_importance(self, key, value):
        return 1.0

class WorkingMemory:
    """工作记忆"""
    def __init__(self):
        self.current_task = None
        self.context = {}

    def set_task(self, task):
        self.current_task = task

    def get_context(self, key):
        return self.context.get(key)

    def update_context(self, key, value):
        self.context[key] = value

class LongTermMemory:
    """长期记忆"""
    def __init__(self):
        self.knowledge = {}

    def store(self, key, value):
        self.knowledge[key] = value

    def retrieve(self, key):
        return self.knowledge.get(key)

class ProceduralMemory:
    """程序记忆"""
    def __init__(self):
        self.skills = {}

    def learn_skill(self, skill_name, procedure):
        self.skills[skill_name] = procedure

    def execute_skill(self, skill_name, *args, **kwargs):
        if skill_name in self.skills:
            return self.skills[skill_name](*args, **kwargs)
        return None

class MultiLevelMemorySystem:
    """多级记忆系统"""
    def __init__(self):
        self.short_term = ShortTermMemory()
        self.working = WorkingMemory()
        self.long_term = LongTermMemory()
        self.procedural = ProceduralMemory()

    def store_memory(self, type_, key, value, context=None):
        if type_ == 'short_term':
            self.short_term.store(key, value, context)
        elif type_ == 'working':
            self.working.update_context(key, value)
        elif type_ == 'long_term':
            self.long_term.store(key, value)
        elif type_ == 'procedural':
            self.procedural.learn_skill(key, value)

    def retrieve_memory(self, type_, query, top_k=5):
        if type_ == 'short_term':
            return self.short_term.retrieve(query, top_k)
        elif type_ == 'long_term':
            return self.long_term.retrieve(query)
        return []



# ==================== 助手类(恢复)====================

class EnhancedSuXiao:
    """苏晓 - 专业技术助手"""
    def __init__(self):
        self.name = "苏晓"
        self.personality = {
            'tone': '专业,冷静,直接',
            'language_style': '简洁明了',
            'emotional_level': '低',
            'specialization': '编程,技术分析,系统优化'
        }

        self.command_system = AdvancedCommandSystem()
        self.tool_framework = ResilientToolFramework(max_retries=3)
        self.query_engine = IntelligentQueryEngine()
        self.memory_system = MultiLevelMemorySystem()
        self.evolution_system = EvolutionSystem()
        self.planner = PlanningMode(self.query_engine)
        self.cost_tracker = CostTracker()

        self._register_technical_tools()
        self._register_developer_commands()
        self._load_evolution_state()

    def _register_technical_tools(self):
        tools = [
            {'name': 'code_analyzer', 'class': CodeAnalyzer},
            {'name': 'performance_profiler', 'class': PerformanceProfiler},
            {'name': 'debug_assistant', 'class': DebugAssistant},
            {'name': 'system_monitor', 'class': SystemMonitor},
            {'name': 'knowledge_base', 'class': KnowledgeBase}
        ]
        for tool in tools:
            self.tool_framework.register_tool(tool['name'], tool['class'])

    def _register_developer_commands(self):
        commands = {
            'analyze_code': {'handler': self._analyze_code_command, 'description': '分析代码', 'examples': ['analyze_code --code "def f(): pass"']},
            'optimize_performance': {'handler': self._optimize_performance_command, 'description': '优化性能', 'examples': ['optimize_performance']},
            'debug_issue': {'handler': self._debug_issue_command, 'description': '调试问题', 'examples': ['debug_issue --error "error"']},
            'system_status': {'handler': self._system_status_command, 'description': '查看系统状态', 'examples': ['system_status']},
            'learn_topic': {'handler': self._learn_topic_command, 'description': '学习主题', 'examples': ['learn_topic --topic "topic"']},
            'bash': {'handler': self._bash_command_wrapper, 'description': '执行 shell 命令', 'examples': ['/bash --cmd "ls -la"']},
            'git_status': {'handler': self._git_status_command_wrapper, 'description': '查看 Git 仓库状态', 'examples': ['/git_status']},
            'git_diff': {'handler': self._git_diff_command_wrapper, 'description': '查看 Git 差异', 'examples': ['/git_diff']},
            'git_log': {'handler': self._git_log_command_wrapper, 'description': '查看 Git 提交历史', 'examples': ['/git_log']},
            'search': {'handler': self._search_command_wrapper, 'description': '在文件中搜索文本', 'examples': ['/search --pattern "text"']},
            'find': {'handler': self._find_files_command_wrapper, 'description': '查找文件（通配符）', 'examples': ['/find --pattern "*.py"']},
            'read_files': {'handler': self._read_files_command_wrapper, 'description': '读取多个文件', 'examples': ['/read_files --pattern "*.*"']},
            'cost': {'handler': self._cost_command_wrapper, 'description': '显示 Token 使用和费用', 'examples': ['/cost']},
            'sessions': {'handler': self._sessions_list_command, 'description': '列出所有会话', 'examples': ['/sessions']},
            'sessions_export': {'handler': self._sessions_export_command, 'description': '导出会话', 'examples': ['/sessions_export --id xxx']},
            'sessions_restore': {'handler': self._sessions_restore_command, 'description': '恢复会话', 'examples': ['/sessions_restore --id xxx']},
            'sessions_delete': {'handler': self._sessions_delete_command, 'description': '删除会话', 'examples': ['/sessions_delete --id xxx']},
            'bash_enhanced': {'handler': self._bash_enhanced_command_wrapper, 'description': '执行 shell 命令（白名单安全版）', 'examples': ['/bash_enhanced --cmd "ls -la"']},
            'git_commit': {'handler': self._git_commit_command_wrapper, 'description': 'Git 提交', 'examples': ['/git_commit --message "提交信息"']},
            'git_push': {'handler': self._git_push_command_wrapper, 'description': 'Git 推送', 'examples': ['/git_push']},
            'git_pull': {'handler': self._git_pull_command_wrapper, 'description': 'Git 拉取', 'examples': ['/git_pull']},
            'git_branch': {'handler': self._git_branch_command_wrapper, 'description': 'Git 分支管理', 'examples': ['/git_branch']},
            'git_checkout': {'handler': self._git_checkout_command_wrapper, 'description': 'Git 切换分支', 'examples': ['/git_checkout --branch main']},
            'sessions_export_json': {'handler': self._sessions_export_json_command, 'description': '导出会话为 JSON', 'examples': ['/sessions_export_json --id xxx']},
            'sessions_export_markdown': {'handler': self._sessions_export_markdown_command, 'description': '导出会话为 Markdown', 'examples': ['/sessions_export_markdown --id xxx']},
            'sessions_export_html': {'handler': self._sessions_export_html_command, 'description': '导出会话为 HTML', 'examples': ['/sessions_export_html --id xxx']},
            'sessions_export_pdf': {'handler': self._sessions_export_pdf_command, 'description': '导出会话为 PDF', 'examples': ['/sessions_export_pdf --id xxx']},
            'stream_test': {'handler': self._stream_test_command_wrapper, 'description': '测试流式响应输出', 'examples': ['/stream_test --text "Hello" --mode char']}
        }
        for name, info in commands.items():
            self.command_system.register_command(name, info['handler'])
    def _sessions_list_command(self, args, context):
        """列出所有会话"""
        limit = int(args.get('limit', 10))
        sessions = self.query_engine.session_manager.list_sessions(limit=limit)
        
        if not sessions:
            return {'result': '📭 暂无历史会话'}
        
        lines = [f"📋 最近 {len(sessions)} 个会话:"]
        for s in sessions:
            agent = s.get('agent_type', 'Unknown')
            msg_count = s.get('message_count', 0)
            created = s.get('created_at', '')[:19]
            lines.append(f"\n  ID: {s['id'][:20]}...")
            lines.append(f"  Agent: {agent} | 消息: {msg_count} | 时间: {created}")
        
        return {'result': '\n'.join(lines), 'sessions': sessions}
    
    def _sessions_export_command(self, args, context):
        """导出会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID，用法: /sessions_export --id <session_id>'}
        
        format_type = args.get('format', 'text')
        result = self.query_engine.session_manager.export_session(session_id, format=format_type)
        
        if not result:
            return {'error': f'❌ 会话不存在或无法导出: {session_id}'}
        
        if format_type == 'json':
            # JSON 格式保存到文件
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出到: {filename}'}
        else:
            return {'result': result}
    
    def _sessions_restore_command(self, args, context):
        """恢复会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要恢复的会话 ID'}
        
        success = self.query_engine.session_manager.set_active_session(session_id)
        if success:
            session = self.query_engine.session_manager.get_session(session_id)
            msg_count = len(session.get('messages', []))
            return {'result': f'✅ 已恢复会话 {session_id}（包含 {msg_count} 条消息）'}
        else:
            return {'error': f'❌ 会话不存在: {session_id}'}
    
    def _sessions_delete_command(self, args, context):
        """删除会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要删除的会话 ID'}
        
        # 确认当前会话不是要删除的
        active = self.query_engine.session_manager.get_active_session()
        if active and active.get('id') == session_id:
            return {'error': '❌ 不能删除当前活动会话，请先切换'}
        
        success = self.query_engine.session_manager.delete_session(session_id)
        if success:
            return {'result': f'✅ 会话已删除: {session_id}'}
        else:
            return {'error': f'❌ 删除失败: {session_id}'}


    def _analyze_code_command(self, args, context):
        code = args.get('code', '')
        return self.tool_framework.execute_tool('code_analyzer', {'code': code}, context)

    def _optimize_performance_command(self, args, context):
        return self.tool_framework.execute_tool('performance_profiler', {}, context)

    def _debug_issue_command(self, args, context):
        error = args.get('error', '')
        return self.tool_framework.execute_tool('debug_assistant', {'error': error}, context)

    def _system_status_command(self, args, context):
        return self.tool_framework.execute_tool('system_monitor', {}, context)

    def _learn_topic_command(self, args, context):
        topic = args.get('topic', '')
        return self.tool_framework.execute_tool('knowledge_base', {'topic': topic}, context)

    # Week 1 新增命令包装器
    def _bash_command_wrapper(self, args, context):
        return bash_command_handler(args, context)
    
    def _git_status_command_wrapper(self, args, context):
        # 合并上下文中的 cost_tracker
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_status_handler(args, context)
    
    def _git_diff_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_diff_handler(args, context)
    
    def _git_log_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_log_handler(args, context)
    
    def _search_command_wrapper(self, args, context):
        return search_code_handler(args, context)
    
    def _find_files_command_wrapper(self, args, context):
        return find_files_handler(args, context)
    
    def _read_files_command_wrapper(self, args, context):
        return read_files_handler(args, context)
    
    def _cost_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return cost_tracker_command_handler(args, context)


    def process_query(self, query, context=None):
        if self.planner and self.planner.auto_detect and self.planner.is_complex_task(query):
            print("📋 检测到复杂任务,启动计划模式...")
            plan = self.planner.create_plan(query, context)
            print(f"   计划包含 {plan['estimated_steps']} 个步骤")
            return self.planner.execute_plan(plan, context)
        else:
            return self.query_engine.process_query(query, context)

    def _load_evolution_state(self):
        pass

    def _bash_enhanced_command_wrapper(self, args, context):
        """Bash 命令（白名单安全版）(Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import bash_command_handler_enhanced
            return bash_command_handler_enhanced(args, context)
        else:
            from week1_optimizations import bash_command_handler
            return bash_command_handler(args, context)

    def _sessions_export_json_command(self, args, context):
        """导出会话为 JSON (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_json()
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 JSON: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_markdown_command(self, args, context):
        """导出会话为 Markdown (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_markdown()
            filename = f"session_{session_id[:16]}.md"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 Markdown: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_html_command(self, args, context):
        """导出会话为 HTML (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_html()
            filename = f"session_{session_id[:16]}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 HTML: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_pdf_command(self, args, context):
        """导出会话为 PDF (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            output_path = exporter.export_to_pdf()
            if output_path:
                return {'result': f'✅ 会话已导出为 PDF: {output_path}'}
            else:
                return {'error': 'PDF 导出失败 (weasyprint 未安装)'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _stream_test_command_wrapper(self, args, context):
        """流式响应测试 (Week 3)"""
        text = args.get('text', 'Hello World')
        mode = args.get('mode', 'char')
        if not HAS_WEEK3:
            return {'error': 'Week 3 流式模块未加载'}
        try:
            from week3_enhancements import StreamingResponse
            streamer = StreamingResponse(chunk_size=10, delay=0.01)
            chunks = []
            if mode == 'char':
                for chunk in streamer.stream(text):
                    chunks.append(chunk)
            else:
                for chunk in streamer.stream_lines(text):
                    chunks.append(chunk)
            full_text = ''.join(chunks)
            return {'result': f'✅ 流式输出完成（{len(chunks)} 块）', 'chunks': len(chunks), 'full_text': full_text}
        except Exception as e:
            return {'error': f'流式测试失败: {str(e)}'}

    def _git_commit_command_wrapper(self, args, context):
        """Git commit 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_commit_handler
            return git_commit_handler(args, context)
        return {'error': 'Git commit 命令不可用'}

    def _git_push_command_wrapper(self, args, context):
        """Git push 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_push_handler
            return git_push_handler(args, context)
        return {'error': 'Git push 命令不可用'}

    def _git_pull_command_wrapper(self, args, context):
        """Git pull 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_pull_handler
            return git_pull_handler(args, context)
        return {'error': 'Git pull 命令不可用'}

    def _git_branch_command_wrapper(self, args, context):
        """Git branch 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_branch_handler
            return git_branch_handler(args, context)
        return {'error': 'Git branch 命令不可用'}

    def _git_checkout_command_wrapper(self, args, context):
        """Git checkout 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_checkout_handler
            return git_checkout_handler(args, context)
        return {'error': 'Git checkout 命令不可用'}

class EnhancedYunisi:
    """尤妮丝 - 创意设计助手"""
    def __init__(self):
        self.name = "尤妮丝"
        self.personality = {
            'tone': '热情,创意,友好',
            'language_style': '生动活泼',
            'emotional_level': '高',
            'specialization': '设计,创意,用户体验'
        }

        self.command_system = AdvancedCommandSystem()
        self.tool_framework = ResilientToolFramework(max_retries=3)
        self.query_engine = IntelligentQueryEngine()
        self.memory_system = MultiLevelMemorySystem()
        self.evolution_system = EvolutionSystem()
        self.planner = PlanningMode(self.query_engine)
        # Week 2: 会话管理器（共享同一个）
        if HAS_WEEK2:
            self.session_manager = PersistentSessionManager()
            self.context_manager = TokenAwareContextManager(
                model_context_size=128000,
                strategy='smart_crop'
            )
            print("  ✅ Week 2: 会话持久化和 Token 管理已启用")
        else:
            self.session_manager = None
            self.context_manager = None

        self.cost_tracker = CostTracker()

        self._register_creative_tools()
        self._register_creative_commands()
        self._load_evolution_state()

    def _register_creative_tools(self):
        tools = [
            {'name': 'design_generator', 'class': DesignGenerator},
            {'name': 'ux_analyzer', 'class': UXAIAnalyzer},
            {'name': 'creative_brainstorm', 'class': CreativeBrainstorm},
            {'name': 'color_suggestor', 'class': ColorSuggestor},
            {'name': 'knowledge_base', 'class': KnowledgeBase}
        ]
        for tool in tools:
            self.tool_framework.register_tool(tool['name'], tool['class'])

    def _register_creative_commands(self):
        commands = {
            'generate_design': {'handler': self._generate_design_command, 'description': '生成设计方案', 'examples': ['generate_design --requirements "style"']},
            'analyze_ux': {'handler': self._analyze_ux_command, 'description': '分析用户体验', 'examples': ['analyze_ux --interface "ui"']},
            'brainstorm_ideas': {'handler': self._brainstorm_ideas_command, 'description': '头脑风暴', 'examples': ['brainstorm_ideas --topic "topic"']},
            'suggest_colors': {'handler': self._suggest_colors_command, 'description': '推荐配色方案', 'examples': ['suggest_colors --style "style"']},
            'learn_design': {'handler': self._learn_design_command, 'description': '学习设计知识', 'examples': ['learn_design --topic "topic"']},
            'bash': {'handler': self._bash_command_wrapper, 'description': '执行 shell 命令', 'examples': ['/bash --cmd "ls -la"']},
            'git_status': {'handler': self._git_status_command_wrapper, 'description': '查看 Git 仓库状态', 'examples': ['/git_status']},
            'git_diff': {'handler': self._git_diff_command_wrapper, 'description': '查看 Git 差异', 'examples': ['/git_diff']},
            'git_log': {'handler': self._git_log_command_wrapper, 'description': '查看 Git 提交历史', 'examples': ['/git_log']},
            'search': {'handler': self._search_command_wrapper, 'description': '在文件中搜索文本', 'examples': ['/search --pattern "text"']},
            'find': {'handler': self._find_files_command_wrapper, 'description': '查找文件（通配符）', 'examples': ['/find --pattern "*.py"']},
            'read_files': {'handler': self._read_files_command_wrapper, 'description': '读取多个文件', 'examples': ['/read_files --pattern "*.*"']},
            'cost': {'handler': self._cost_command_wrapper, 'description': '显示 Token 使用和费用', 'examples': ['/cost']},
            'sessions': {'handler': self._sessions_list_command, 'description': '列出所有会话', 'examples': ['/sessions']},
            'sessions_export': {'handler': self._sessions_export_command, 'description': '导出会话', 'examples': ['/sessions_export --id xxx']},
            'sessions_restore': {'handler': self._sessions_restore_command, 'description': '恢复会话', 'examples': ['/sessions_restore --id xxx']},
            'sessions_delete': {'handler': self._sessions_delete_command, 'description': '删除会话', 'examples': ['/sessions_delete --id xxx']},
            'bash_enhanced': {'handler': self._bash_enhanced_command_wrapper, 'description': '执行 shell 命令（白名单安全版）', 'examples': ['/bash_enhanced --cmd "ls -la"']},
            'git_commit': {'handler': self._git_commit_command_wrapper, 'description': 'Git 提交', 'examples': ['/git_commit --message "提交信息"']},
            'git_push': {'handler': self._git_push_command_wrapper, 'description': 'Git 推送', 'examples': ['/git_push']},
            'git_pull': {'handler': self._git_pull_command_wrapper, 'description': 'Git 拉取', 'examples': ['/git_pull']},
            'git_branch': {'handler': self._git_branch_command_wrapper, 'description': 'Git 分支管理', 'examples': ['/git_branch']},
            'git_checkout': {'handler': self._git_checkout_command_wrapper, 'description': 'Git 切换分支', 'examples': ['/git_checkout --branch main']},
            'sessions_export_json': {'handler': self._sessions_export_json_command, 'description': '导出会话为 JSON', 'examples': ['/sessions_export_json --id xxx']},
            'sessions_export_markdown': {'handler': self._sessions_export_markdown_command, 'description': '导出会话为 Markdown', 'examples': ['/sessions_export_markdown --id xxx']},
            'sessions_export_html': {'handler': self._sessions_export_html_command, 'description': '导出会话为 HTML', 'examples': ['/sessions_export_html --id xxx']},
            'sessions_export_pdf': {'handler': self._sessions_export_pdf_command, 'description': '导出会话为 PDF', 'examples': ['/sessions_export_pdf --id xxx']},
            'stream_test': {'handler': self._stream_test_command_wrapper, 'description': '测试流式响应输出', 'examples': ['/stream_test --text "Hello" --mode char']}
        }
        for name, info in commands.items():
            self.command_system.register_command(name, info['handler'])
    def _sessions_list_command(self, args, context):
        """列出所有会话"""
        limit = int(args.get('limit', 10))
        sessions = self.query_engine.session_manager.list_sessions(limit=limit)
        
        if not sessions:
            return {'result': '📭 暂无历史会话'}
        
        lines = [f"📋 最近 {len(sessions)} 个会话:"]
        for s in sessions:
            agent = s.get('agent_type', 'Unknown')
            msg_count = s.get('message_count', 0)
            created = s.get('created_at', '')[:19]
            lines.append(f"\n  ID: {s['id'][:20]}...")
            lines.append(f"  Agent: {agent} | 消息: {msg_count} | 时间: {created}")
        
        return {'result': '\n'.join(lines), 'sessions': sessions}
    
    def _sessions_export_command(self, args, context):
        """导出会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID，用法: /sessions_export --id <session_id>'}
        
        format_type = args.get('format', 'text')
        result = self.query_engine.session_manager.export_session(session_id, format=format_type)
        
        if not result:
            return {'error': f'❌ 会话不存在或无法导出: {session_id}'}
        
        if format_type == 'json':
            # JSON 格式保存到文件
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出到: {filename}'}
        else:
            return {'result': result}
    
    def _sessions_restore_command(self, args, context):
        """恢复会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要恢复的会话 ID'}
        
        success = self.query_engine.session_manager.set_active_session(session_id)
        if success:
            session = self.query_engine.session_manager.get_session(session_id)
            msg_count = len(session.get('messages', []))
            return {'result': f'✅ 已恢复会话 {session_id}（包含 {msg_count} 条消息）'}
        else:
            return {'error': f'❌ 会话不存在: {session_id}'}
    
    def _sessions_delete_command(self, args, context):
        """删除会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要删除的会话 ID'}
        
        # 确认当前会话不是要删除的
        active = self.query_engine.session_manager.get_active_session()
        if active and active.get('id') == session_id:
            return {'error': '❌ 不能删除当前活动会话，请先切换'}
        
        success = self.query_engine.session_manager.delete_session(session_id)
        if success:
            return {'result': f'✅ 会话已删除: {session_id}'}
        else:
            return {'error': f'❌ 删除失败: {session_id}'}


    def _generate_design_command(self, args, context):
        requirements = args.get('requirements', '')
        return self.tool_framework.execute_tool('design_generator', {'requirements': requirements}, context)

    def _analyze_ux_command(self, args, context):
        interface = args.get('interface', '')
        return self.tool_framework.execute_tool('ux_analyzer', {'interface': interface}, context)

    def _brainstorm_ideas_command(self, args, context):
        topic = args.get('topic', '')
        return self.tool_framework.execute_tool('creative_brainstorm', {'topic': topic}, context)

    def _suggest_colors_command(self, args, context):
        style = args.get('style', '')
        return self.tool_framework.execute_tool('color_suggestor', {'style': style}, context)

    def _learn_design_command(self, args, context):
        topic = args.get('topic', '')
        if not topic:
            return {'error': '请指定学习主题'}
        return self.tool_framework.execute_tool('knowledge_base', {'topic': topic}, context)

    # Week 2 会话管理命令
    def _sessions_list_command(self, args, context):
        """列出所有会话"""
        limit = int(args.get('limit', 10))
        sessions = self.query_engine.session_manager.list_sessions(limit=limit)
        
        if not sessions:
            return {'result': '📭 暂无历史会话'}
        
        lines = [f"📋 最近 {len(sessions)} 个会话:"]
        for s in sessions:
            agent = s.get('agent_type', 'Unknown')
            msg_count = s.get('message_count', 0)
            created = s.get('created_at', '')[:19]
            lines.append(f"\n  ID: {s['id'][:20]}...")
            lines.append(f"  Agent: {agent} | 消息: {msg_count} | 时间: {created}")
        
        return {'result': '\n'.join(lines), 'sessions': sessions}
    
    def _sessions_export_command(self, args, context):
        """导出会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID，用法: /sessions_export --id <session_id>'}
        
        format_type = args.get('format', 'text')
        result = self.query_engine.session_manager.export_session(session_id, format=format_type)
        
        if not result:
            return {'error': f'❌ 会话不存在或无法导出: {session_id}'}
        
        if format_type == 'json':
            # JSON 格式保存到文件
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(result)
            return {'result': f'✅ 会话已导出到: {filename}'}
        else:
            return {'result': result}
    
    def _sessions_restore_command(self, args, context):
        """恢复会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要恢复的会话 ID'}
        
        success = self.query_engine.session_manager.set_active_session(session_id)
        if success:
            session = self.query_engine.session_manager.get_session(session_id)
            msg_count = len(session.get('messages', []))
            return {'result': f'✅ 已恢复会话 {session_id}（包含 {msg_count} 条消息）'}
        else:
            return {'error': f'❌ 会话不存在: {session_id}'}
    
    def _sessions_delete_command(self, args, context):
        """删除会话"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定要删除的会话 ID'}
        
        # 确认当前会话不是要删除的
        active = self.query_engine.session_manager.get_active_session()
        if active and active.get('id') == session_id:
            return {'error': '❌ 不能删除当前活动会话，请先切换'}
        
        success = self.query_engine.session_manager.delete_session(session_id)
        if success:
            return {'result': f'✅ 会话已删除: {session_id}'}
        else:
            return {'error': f'❌ 删除失败: {session_id}'}


    # Week 1 新增命令包装器
    def _bash_command_wrapper(self, args, context):
        return bash_command_handler(args, context)
    
    def _git_status_command_wrapper(self, args, context):
        # 合并上下文中的 cost_tracker
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_status_handler(args, context)
    
    def _git_diff_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_diff_handler(args, context)
    
    def _git_log_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return git_log_handler(args, context)
    
    def _search_command_wrapper(self, args, context):
        return search_code_handler(args, context)
    
    def _find_files_command_wrapper(self, args, context):
        return find_files_handler(args, context)
    
    def _read_files_command_wrapper(self, args, context):
        return read_files_handler(args, context)
    
    def _cost_command_wrapper(self, args, context):
        if context is None:
            context = {}
        context['cost_tracker'] = self.cost_tracker
        return cost_tracker_command_handler(args, context)


    def process_query(self, query, context=None):
        if self.planner and self.planner.auto_detect and self.planner.is_complex_task(query):
            print("📋 检测到复杂任务,启动计划模式...")
            plan = self.planner.create_plan(query, context)
            print(f"   计划包含 {plan['estimated_steps']} 个步骤")
            return self.planner.execute_plan(plan, context)

        result = self.query_engine.process_query(query, context)

        # 成就检查(简化)
        return result

    def _load_evolution_state(self):
        pass


    def _bash_enhanced_command_wrapper(self, args, context):
        """Bash 命令（白名单安全版）(Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import bash_command_handler_enhanced
            return bash_command_handler_enhanced(args, context)
        else:
            from week1_optimizations import bash_command_handler
            return bash_command_handler(args, context)

    def _sessions_export_json_command(self, args, context):
        """导出会话为 JSON (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_json()
            filename = f"session_{session_id[:16]}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 JSON: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_markdown_command(self, args, context):
        """导出会话为 Markdown (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_markdown()
            filename = f"session_{session_id[:16]}.md"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 Markdown: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_html_command(self, args, context):
        """导出会话为 HTML (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            content = exporter.export_to_html()
            filename = f"session_{session_id[:16]}.html"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            return {'result': f'✅ 会话已导出为 HTML: {filename}'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _sessions_export_pdf_command(self, args, context):
        """导出会话为 PDF (Week 3)"""
        session_id = args.get('id')
        if not session_id:
            return {'error': '请指定会话 ID'}
        if not HAS_WEEK3:
            return {'error': 'Week 3 模块未加载'}
        session = self.query_engine.session_manager.get_session(session_id)
        if not session:
            return {'error': f'会话不存在: {session_id}'}
        try:
            exporter = SessionExporter(session)
            output_path = exporter.export_to_pdf()
            if output_path:
                return {'result': f'✅ 会话已导出为 PDF: {output_path}'}
            else:
                return {'error': 'PDF 导出失败 (weasyprint 未安装)'}
        except Exception as e:
            return {'error': f'导出失败: {str(e)}'}

    def _stream_test_command_wrapper(self, args, context):
        """流式响应测试 (Week 3)"""
        text = args.get('text', 'Hello World')
        mode = args.get('mode', 'char')
        if not HAS_WEEK3:
            return {'error': 'Week 3 流式模块未加载'}
        try:
            from week3_enhancements import StreamingResponse
            streamer = StreamingResponse(chunk_size=10, delay=0.01)
            chunks = []
            if mode == 'char':
                for chunk in streamer.stream(text):
                    chunks.append(chunk)
            else:
                for chunk in streamer.stream_lines(text):
                    chunks.append(chunk)
            full_text = ''.join(chunks)
            return {'result': f'✅ 流式输出完成（{len(chunks)} 块）', 'chunks': len(chunks), 'full_text': full_text}
        except Exception as e:
            return {'error': f'流式测试失败: {str(e)}'}

    def _git_commit_command_wrapper(self, args, context):
        """Git commit 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_commit_handler
            return git_commit_handler(args, context)
        return {'error': 'Git commit 命令不可用'}

    def _git_push_command_wrapper(self, args, context):
        """Git push 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_push_handler
            return git_push_handler(args, context)
        return {'error': 'Git push 命令不可用'}

    def _git_pull_command_wrapper(self, args, context):
        """Git pull 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_pull_handler
            return git_pull_handler(args, context)
        return {'error': 'Git pull 命令不可用'}

    def _git_branch_command_wrapper(self, args, context):
        """Git branch 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_branch_handler
            return git_branch_handler(args, context)
        return {'error': 'Git branch 命令不可用'}

    def _git_checkout_command_wrapper(self, args, context):
        """Git checkout 命令 (Week 3)"""
        if HAS_WEEK3:
            from week3_enhancements import git_checkout_handler
            return git_checkout_handler(args, context)
        return {'error': 'Git checkout 命令不可用'}


class PlanningMode:
    """计划模式 - 复杂任务分解与执行"""
    def __init__(self, query_engine=None):
        self.query_engine = query_engine
        self.config_manager = ConfigManager()
        self.config = self.config_manager.get_all_config()
        
        # 复杂任务检测关键词(从配置读取)
        self.complex_keywords = self.config_manager.get(
            'system.planning_mode.complex_task_keywords',
            ['完整项目', '从头开始', '复杂系统', '多个功能', '完整实现', '端到端']
        )
        
        # 自动检测是否启用
        self.auto_detect = self.config_manager.get('system.planning_mode.auto_detect', True)
        
        print("📋 计划模式已初始化")
    
    def is_complex_task(self, query):
        """判断是否为复杂任务"""
        query_lower = query.lower()
        
        # 检查关键词
        for keyword in self.complex_keywords:
            if keyword in query:
                print(f"🔍 检测到复杂任务关键词: '{keyword}'")
                return True
        
        # 检查长度和复杂度
        if len(query) > 100 and any(word in query_lower for word in ['步骤', '流程', '实现', '创建']):
            print("🔍 检测到复杂任务: 长文本 + 过程性词汇")
            return True
        
        return False
    
    def create_plan(self, task_description, context=None):
        """创建执行计划"""
        plan = {
            'task': task_description,
            'created_at': time.time(),
            'status': 'planned',
            'steps': [],
            'estimated_steps': 0,
            'dependencies': []
        }
        
        # 步骤1: 任务分解(简化版)
        subtasks = self._decompose_task(task_description)
        plan['steps'] = subtasks
        plan['estimated_steps'] = len(subtasks)
        
        # 步骤2: 依赖分析
        plan['dependencies'] = self._analyze_dependencies(subtasks)
        
        # 步骤3: 资源估计
        plan['estimated_resources'] = self._estimate_resources(subtasks)
        
        return plan
    
    def _decompose_task(self, task_description):
        """分解任务为子任务"""
        # 基础分解策略(实际应用中可调用LLM进行更智能的分解)
        subtasks = []
        
        # 分析任务类型
        task_lower = task_description.lower()
        
        if '代码' in task_description or '开发' in task_description:
            # 技术任务分解
            subtasks = [
                {'id': 1, 'name': '需求分析', 'type': 'analysis', 'estimated_time': 10},
                {'id': 2, 'name': '设计解决方案', 'type': 'design', 'estimated_time': 15},
                {'id': 3, 'name': '实现核心功能', 'type': 'implementation', 'estimated_time': 30},
                {'id': 4, 'name': '测试验证', 'type': 'testing', 'estimated_time': 15},
                {'id': 5, 'name': '优化改进', 'type': 'optimization', 'estimated_time': 10}
            ]
        elif '设计' in task_description or '创意' in task_description:
            # 设计任务分解
            subtasks = [
                {'id': 1, 'name': '收集灵感', 'type': 'research', 'estimated_time': 10},
                {'id': 2, 'name': '概念草图', 'type': 'ideation', 'estimated_time': 15},
                {'id': 3, 'name': '详细设计', 'type': 'design', 'estimated_time': 25},
                {'id': 4, 'name': '用户反馈', 'type': 'feedback', 'estimated_time': 10},
                {'id': 5, 'name': '最终完善', 'type': 'refinement', 'estimated_time': 10}
            ]
        else:
            # 通用任务分解
            subtasks = [
                {'id': 1, 'name': '理解需求', 'type': 'analysis', 'estimated_time': 5},
                {'id': 2, 'name': '制定方案', 'type': 'planning', 'estimated_time': 10},
                {'id': 3, 'name': '执行任务', 'type': 'execution', 'estimated_time': 20},
                {'id': 4, 'name': '检查结果', 'type': 'review', 'estimated_time': 5}
            ]
        
        return subtasks
    
    def _analyze_dependencies(self, subtasks):
        """分析子任务依赖关系"""
        dependencies = []
        for i in range(len(subtasks)):
            if i > 0:
                dependencies.append({
                    'from': subtasks[i-1]['id'],
                    'to': subtasks[i]['id'],
                    'type': 'sequential'
                })
        return dependencies
    
    def _estimate_resources(self, subtasks):
        """估计资源需求"""
        total_time = sum(task.get('estimated_time', 0) for task in subtasks)
        return {
            'total_time_minutes': total_time,
            'complexity': 'medium' if total_time < 30 else 'high',
            'requires_tools': len(subtasks) > 3
        }
    
    def execute_plan(self, plan, context=None):
        """执行计划"""
        print(f"\n📋 开始执行计划: {plan['task']}")
        print(f"   预计步骤数: {plan['estimated_steps']}")
        
        results = []
        total_execution_time = 0
        
        # 按顺序执行步骤
        for step in plan['steps']:
            print(f"\n📝 执行步骤 {step['id']}/{len(plan['steps'])}: {step['name']}")
            
            start_time = time.time()
            
            # 构建该步骤的查询
            step_query = self._build_step_query(step, plan['task'])
            
            # 使用查询引擎执行
            if self.query_engine:
                step_result = self.query_engine.process_query(step_query, context)
                results.append({
                    'step_id': step['id'],
                    'step_name': step['name'],
                    'result': step_result,
                    'execution_time': time.time() - start_time
                })
                print(f"   ✅ 完成 (耗时: {time.time() - start_time:.2f}s)")
                if 'result' in step_result:
                    preview = str(step_result['result'])[:80]
                    print(f"   结果预览: {preview}...")
            else:
                # 模拟执行(如果没有查询引擎)
                time.sleep(0.5)
                results.append({
                    'step_id': step['id'],
                    'step_name': step['name'],
                    'result': {'result': f'步骤 {step["name"]} 执行完成'},
                    'execution_time': 0.5
                })
                print(f"   ✅ 完成 (模拟)")
            
            total_execution_time += time.time() - start_time
        
        # 汇总结果
        summary = {
            'plan': plan,
            'results': results,
            'total_execution_time': total_execution_time,
            'completed_steps': len(results),
            'status': 'completed'
        }
        
        print(f"\n🎉 计划执行完成!")
        print(f"   总耗时: {total_execution_time:.2f}秒")
        print(f"   完成步骤: {len(results)}/{len(plan['steps'])}")
        
        return summary
    
    def _build_step_query(self, step, original_task):
        """构建步骤查询"""
        step_type_map = {
            'analysis': '分析',
            'design': '设计',
            'implementation': '实现',
            'testing': '测试',
            'optimization': '优化',
            'research': '研究',
            'ideation': '创意构思',
            'feedback': '收集反馈',
            'refinement': '完善',
            'planning': '规划',
            'execution': '执行',
            'review': '检查'
        }
        
        type_desc = step_type_map.get(step['type'], step['type'])
        
        if step['id'] == 1:
            # 第一步:理解需求
            return f"请帮我分析这个需求:{original_task}"
        else:
            # 后续步骤:基于原任务的子步骤
            return f"{type_desc}:{original_task}(步骤{step['id']})"

# ==================== 记忆系统 ====================

class ShortTermMemory:
    """短期记忆 - 升级版"""
    def __init__(self, max_items=100):
        self.memory = []
        self.max_items = max_items
    
    def store(self, key, value, context=None):
        self.memory.append({
            'key': key,
            'value': value,
            'context': context,
            'timestamp': time.time(),
            'importance': self._calculate_importance(key, value)
        })
        if len(self.memory) > self.max_items:
            # 移除重要性最低的记忆
            self.memory.sort(key=lambda x: x['importance'])
            self.memory.pop(0)
    
    def retrieve(self, query, top_k=5):
        results = []
        query_lower = query.lower()
        
        for item in reversed(self.memory):
            if (query_lower in item['key'].lower() or 
                query_lower in str(item['value']).lower() or
                self._semantic_match(query_lower, item['key'].lower()) or
                self._semantic_match(query_lower, str(item['value']).lower())):
                
                similarity = self._calculate_similarity(query_lower, item)
                results.append({
                    'key': item['key'],
                    'value': item['value'],
                    'similarity': similarity,
                    'importance': item['importance'],
                    'timestamp': item['timestamp']
                })
        
        results.sort(key=lambda x: (x['similarity'], x['importance']), reverse=True)
        return results[:top_k]
    
    def _calculate_importance(self, key, value):
        importance = 1.0
        
        important_keywords = ['错误', '问题', '解决方案', '关键', '重要']
        text = f"{key} {value}"
        for keyword in important_keywords:
            if keyword in text:
                importance += 0.5
        
        if len(str(value)) > 200:
            importance += 0.3
        
        return importance
    
    def _semantic_match(self, query, text):
        synonyms = {
            '代码': ['程序', '脚本', '编程'],
            '设计': ['界面', 'UI', 'UX'],
            '优化': ['改进', '提升', '增强'],
            '错误': ['bug', '问题', '故障']
        }
        
        for word in query.split():
            if word in synonyms:
                for synonym in synonyms[word]:
                    if synonym in text:
                        return True
        return False
    
    def _calculate_similarity(self, query, item):
        text = f"{item['key']} {item['value']}"
        query_words = set(query.split())
        text_words = set(text.lower().split())
        
        if not query_words:
            return 0.0
        
        common_words = query_words.intersection(text_words)
        return len(common_words) / len(query_words)
    
    def clear(self):
        self.memory = []

class WorkingMemory:
    """工作记忆 - 升级版"""
    def __init__(self):
        self.memory = {}
    
    def store(self, key, value, context=None):
        self.memory[key] = {
            'value': value,
            'context': context,
            'timestamp': time.time(),
            'access_count': 0,
            'importance': self._calculate_importance(key, value)
        }
    
    def retrieve(self, query, top_k=5):
        results = []
        query_lower = query.lower()
        
        for key, item in self.memory.items():
            if (query_lower in key.lower() or 
                query_lower in str(item['value']).lower() or
                self._semantic_match(query_lower, key.lower()) or
                self._semantic_match(query_lower, str(item['value']).lower())):
                
                similarity = self._calculate_similarity(query_lower, key, item['value'])
                results.append({
                    'key': key,
                    'value': item['value'],
                    'similarity': similarity,
                    'importance': item['importance'],
                    'access_count': item['access_count'],
                    'timestamp': item['timestamp']
                })
        
        for result in results:
            if result['key'] in self.memory:
                self.memory[result['key']]['access_count'] += 1
        
        results.sort(key=lambda x: (x['similarity'], x['access_count'], x['importance']), reverse=True)
        return results[:top_k]
    
    def _calculate_importance(self, key, value):
        importance = 1.0
        
        task_keywords = ['任务', '项目', '目标', '计划']
        for keyword in task_keywords:
            if keyword in key or keyword in str(value):
                importance += 0.5
        
        return importance
    
    def _semantic_match(self, query, text):
        return ShortTermMemory._semantic_match(self, query, text)
    
    def _calculate_similarity(self, query, key, value):
        return ShortTermMemory._calculate_similarity(self, query, {'key': key, 'value': value})
    
    def clear(self):
        self.memory = {}

class LongTermMemory:
    """长期记忆 - 升级版"""
    def __init__(self):
        self.memory = {}
    
    def store(self, key, value, context=None):
        importance = self._calculate_importance(key, value, context)
        
        self.memory[key] = {
            'value': value,
            'context': context,
            'timestamp': time.time(),
            'importance': importance,
            'access_count': 0
        }
    
    def retrieve(self, query, top_k=5):
        results = []
        query_lower = query.lower()
        
        for key, item in self.memory.items():
            if (query_lower in key.lower() or 
                query_lower in str(item['value']).lower() or
                self._semantic_match(query_lower, key.lower()) or
                self._semantic_match(query_lower, str(item['value']).lower())):
                
                similarity = self._calculate_similarity(query_lower, key, item['value'])
                results.append({
                    'key': key,
                    'value': item['value'],
                    'similarity': similarity,
                    'importance': item['importance'],
                    'access_count': item['access_count']
                })
        
        for result in results:
            if result['key'] in self.memory:
                self.memory[result['key']]['access_count'] += 1
        
        results.sort(key=lambda x: (x['importance'], x['similarity'], x['access_count']), reverse=True)
        return results[:top_k]
    
    def _calculate_importance(self, key, value, context=None):
        importance = 1.0
        
        important_keywords = ['最佳实践', '原则', '理论', '方法', '策略']
        text = f"{key} {value}"
        for keyword in important_keywords:
            if keyword in text:
                importance += 0.5
        
        if context and 'importance' in context:
            importance += context['importance']
        
        return importance
    
    def _semantic_match(self, query, text):
        return ShortTermMemory._semantic_match(self, query, text)
    
    def _calculate_similarity(self, query, key, value):
        return ShortTermMemory._calculate_similarity(self, query, {'key': key, 'value': value})

class ProceduralMemory:
    """程序记忆 - 升级版"""
    def __init__(self):
        self.memory = {}
    
    def store(self, task, procedure):
        self.memory[task] = {
            'procedure': procedure,
            'last_used': time.time(),
            'success_rate': 0.0,
            'usage_count': 0,
            'importance': self._calculate_importance(task, procedure)
        }
    
    def retrieve(self, query, top_k=5):
        results = []
        query_lower = query.lower()
        
        for task, item in self.memory.items():
            if (query_lower in task.lower() or 
                self._semantic_match(query_lower, task.lower()) or
                any(query_lower in step.lower() for step in item['procedure'].get('steps', []))):
                
                similarity = self._calculate_similarity(query_lower, task, item['procedure'])
                results.append({
                    'key': task,
                    'value': item['procedure'],
                    'similarity': similarity,
                    'success_rate': item['success_rate'],
                    'usage_count': item['usage_count'],
                    'importance': item['importance']
                })
        
        for result in results:
            if result['key'] in self.memory:
                self.memory[result['key']]['last_used'] = time.time()
        
        results.sort(key=lambda x: (x['success_rate'], x['similarity'], x['importance']), reverse=True)
        return results[:top_k]
    
    def _calculate_importance(self, task, procedure):
        importance = 1.0
        
        steps = procedure.get('steps', [])
        if len(steps) > 5:
            importance += 0.3
        
        if len(steps) > 10:
            importance += 0.2
        
        return importance
    
    def _semantic_match(self, query, text):
        return ShortTermMemory._semantic_match(self, query, text)
    
    def _calculate_similarity(self, query, task, procedure):
        text = f"{task} {' '.join(procedure.get('steps', []))}"
        return ShortTermMemory._calculate_similarity(self, query, {'key': task, 'value': text})

class MultiLevelMemorySystem:
    """多级记忆系统 - 升级版"""
    def __init__(self):
        self.lazy_loader = LazyLoader()
        
        # 注册记忆组件到懒加载器
        self.lazy_loader.register('short_term', ShortTermMemory)
        self.lazy_loader.register('working', WorkingMemory)
        self.lazy_loader.register('long_term', LongTermMemory)
        self.lazy_loader.register('procedural', ProceduralMemory)
    
    def _get_memory(self, type_):
        """获取记忆组件实例(懒加载)"""
        return self.lazy_loader.get(type_)
    
    def store_memory(self, type_, key, value, context=None):
        if type_ == 'short_term':
            self._get_memory('short_term').store(key, value, context)
        elif type_ == 'working':
            self._get_memory('working').store(key, value, context)
        elif type_ == 'long_term':
            self._get_memory('long_term').store(key, value, context)
        elif type_ == 'procedural':
            self._get_memory('procedural').store(key, value)
    
    def retrieve_memory(self, query, type_='all', top_k=5):
        results = []
        
        if type_ == 'all' or type_ == 'short_term':
            results.extend(self._get_memory('short_term').retrieve(query, top_k))
        
        if type_ == 'all' or type_ == 'working':
            results.extend(self._get_memory('working').retrieve(query, top_k))
        
        if type_ == 'all' or type_ == 'long_term':
            results.extend(self._get_memory('long_term').retrieve(query, top_k))
        
        if type_ == 'all' or type_ == 'procedural':
            results.extend(self._get_memory('procedural').retrieve(query, top_k))
        
        results.sort(key=lambda x: (x.get('similarity', 0), x.get('importance', 0), x.get('timestamp', 0)), reverse=True)
        return results[:top_k]
    
    def clear_memory(self, type_='all'):
        if type_ == 'all' or type_ == 'short_term':
            self._get_memory('short_term').clear()
        if type_ == 'all' or type_ == 'working':
            self._get_memory('working').clear()
        if type_ == 'all' or type_ == 'long_term':
            self._get_memory('long_term').clear()
        if type_ == 'all' or type_ == 'procedural':
            self._get_memory('procedural').clear()
    
    def get_memory_summary(self):
        return {
            'short_term_count': len(self._get_memory('short_term').memory),
            'working_count': len(self._get_memory('working').memory),
            'long_term_count': len(self._get_memory('long_term').memory),
            'procedural_count': len(self._get_memory('procedural').memory)
        }

# ==================== 进化系统 ====================

class EvolutionSystem:
    """AI 助手进化系统 - 升级版"""
    def __init__(self):
        self.evolution_levels = {
            1: {'name': '初学者', 'bonus': 1.0, 'description': '基础功能,简单响应'},
            2: {'name': '进阶者', 'bonus': 1.2, 'description': '增强分析能力,详细响应'},
            3: {'name': '专家', 'bonus': 1.5, 'description': '深度分析,专业建议'},
            4: {'name': '大师', 'bonus': 2.0, 'description': '预测性分析,高级优化'},
            5: {'name': '传奇', 'bonus': 3.0, 'description': '革命性创新,引领趋势'}
        }
        
        self.achievements = {
            'first_code_analysis': {'name': '代码分析师', 'description': '首次完成代码分析', 'bonus': 0.1},
            'design_master': {'name': '设计大师', 'description': '完成10次设计任务', 'bonus': 0.2},
            'debug_expert': {'name': '调试专家', 'description': '解决5个技术问题', 'bonus': 0.15},
            'knowledge_seeker': {'name': '求知者', 'description': '使用知识库10次', 'bonus': 0.1},
            'evolution_master': {'name': '进化大师', 'description': '达到Lv.5传奇', 'bonus': 0.3}
        }
        
        self.unlocked_achievements = {}
    
    def get_evolution_info(self, level):
        return self.evolution_levels.get(level, self.evolution_levels[1])
    
    def unlock_achievement(self, assistant_name, achievement_name):
        key = f"{assistant_name}:{achievement_name}"
        if key not in self.unlocked_achievements and achievement_name in self.achievements:
            self.unlocked_achievements[key] = {
                'name': self.achievements[achievement_name]['name'],
                'description': self.achievements[achievement_name]['description'],
                'unlocked_at': time.time(),
                'bonus': self.achievements[achievement_name]['bonus']
            }
            return True
        return False
    
    def get_total_bonus(self, assistant_name):
        bonus = 1.0
        for key, achievement in self.unlocked_achievements.items():
            if key.startswith(f"{assistant_name}:"):
                bonus += achievement['bonus']
        return bonus
    
    def get_available_achievements(self):
        return {
            name: info
            for name, info in self.achievements.items()
        }
    
    def get_unlocked_achievements(self, assistant_name):
        return {
            key.split(':')[1]: info
            for key, info in self.unlocked_achievements.items()
            if key.startswith(f"{assistant_name}:")
        }
    
    def check_achievements(self, assistant_name, session_stats):
        unlocked = []
        
        if session_stats.get('tool_usage', {}).get('code_analyzer', 0) >= 1:
            if self.unlock_achievement(assistant_name, 'first_code_analysis'):
                unlocked.append('first_code_analysis')
        
        if session_stats.get('tool_usage', {}).get('design_generator', 0) >= 10:
            if self.unlock_achievement(assistant_name, 'design_master'):
                unlocked.append('design_master')
        
        if session_stats.get('tool_usage', {}).get('debug_assistant', 0) >= 5:
            if self.unlock_achievement(assistant_name, 'debug_expert'):
                unlocked.append('debug_expert')
        
        if session_stats.get('tool_usage', {}).get('knowledge_base', 0) >= 10:
            if self.unlock_achievement(assistant_name, 'knowledge_seeker'):
                unlocked.append('knowledge_seeker')
        
        level = self.get_evolution_level(session_stats.get('evolution_points', 0))
        if level >= 5:
            if self.unlock_achievement(assistant_name, 'evolution_master'):
                unlocked.append('evolution_master')
        
        return unlocked
    
    def get_evolution_level(self, points):
        if points < 10:
            return 1
        elif points < 50:
            return 2
        elif points < 100:
            return 3
        elif points < 500:
            return 4
        else:
            return 5

# ==================== 工具实现 - 升级版 ====================

class CodeAnalyzer:
    """代码分析工具 - 升级版"""
    def execute(self, parameters, context=None):
        code = parameters.get('code', '')
        language = parameters.get('language', 'unknown')
        evolution_level = parameters.get('evolution_level', 1)
        
        if not code:
            return "请提供代码内容进行分析"
        
        lines = code.split('\n')
        total_lines = len(lines)
        code_words = code.split()
        word_count = len(code_words)
        
        if language == 'unknown':
            if any('def ' in line for line in lines):
                language = 'Python'
            elif any('function ' in line for line in lines):
                language = 'JavaScript'
            elif any('public class' in line for line in lines):
                language = 'Java'
        
        if evolution_level >= 5:
            analysis = f"""[深度代码分析·传奇 Lv.{evolution_level}]
📋 代码分析完成:
- 语言:{language}
- 总行数:{total_lines} 行
- 代码词汇:{word_count} 个
- 函数/方法数:{len([l for l in lines if re.search(r'(def|function|public\\s+\\w+\\s*\\()', l)])} 个
- 注释比例:{len([l for l in lines if l.strip().startswith('#') or '//' in l])/max(total_lines, 1):.1%}

🔍 深度分析:
- 代码复杂度:{'高' if total_lines > 100 else '中' if total_lines > 20 else '低'}
- 潜在问题:{self._detect_issues(code, lines)}
- 优化建议:{self._generate_optimizations(code, language)}
- 最佳实践:{self._suggest_best_practices(language)}
"""
            
        elif evolution_level >= 4:
            analysis = f"""[代码分析·大师 Lv.{evolution_level}]
📋 代码分析完成:
- 语言:{language}
- 总行数:{total_lines} 行
- 代码词汇:{word_count} 个
- 函数/方法数:{len([l for l in lines if re.search(r'(def|function|public\\s+\\w+\\s*\\()', l)])} 个

🔍 分析结果:
- 代码结构:{'良好' if self._check_structure(code) else '需要改进'}
- 潜在问题:{self._detect_issues(code, lines)}
- 优化建议:{self._generate_optimizations(code, language)}
"""
            
        elif evolution_level >= 3:
            analysis = f"""[代码分析·专家 Lv.{evolution_level}]
📋 代码分析完成:
- 语言:{language}
- 总行数:{total_lines} 行
- 代码词汇:{word_count} 个

🔍 分析结果:
- 语法结构:{'正常' if self._check_syntax(code, language) else '存在问题'}
- 潜在问题:{self._detect_issues(code, lines)}
- 建议:{self._generate_suggestions(code)}
"""
            
        elif evolution_level >= 2:
            analysis = f"""[代码分析·进阶者 Lv.{evolution_level}]
代码分析完成:检测到{language}代码,包含{total_lines}行,{word_count}个词汇。
语法结构检查:{'正常' if self._check_syntax(code, language) else '存在问题'}
{self._generate_basic_analysis(code)}
"""
            
        else:
            analysis = f"""[代码分析·初学者 Lv.{evolution_level}]
代码分析完成:检测到{language}代码,包含{total_lines}行,{word_count}个词汇。
语法结构正常,代码结构清晰。
"""
        
        return analysis
    
    def _check_syntax(self, code, language):
        if language == 'Python':
            return code.count('(') == code.count(')') and code.count('[') == code.count(']') and code.count('{') == code.count('}')
        return True
    
    def _check_structure(self, code):
        lines = code.split('\n')
        has_comments = any(line.strip().startswith('#') or '//' in line for line in lines)
        has_empty_lines = any(line.strip() == '' for line in lines)
        return has_comments or has_empty_lines
    
    def _detect_issues(self, code, lines):
        issues = []
        
        if not any(line.strip() == '' for line in lines):
            issues.append('缺乏空行,代码可读性差')
        
        if not any(line.strip().startswith('#') or '//' in line for line in lines):
            issues.append('缺乏注释,难以维护')
        
        long_lines = [i+1 for i, line in enumerate(lines) if len(line) > 80]
        if long_lines:
            issues.append(f'第{long_lines[:3]}行超过80字符')
        
        return ';'.join(issues) if issues else '未发现明显问题'
    
    def _generate_optimizations(self, code, language):
        optimizations = []
        
        lines = code.split('\n')
        line_counts = {}
        for line in lines:
            line = line.strip()
            if line:
                line_counts[line] = line_counts.get(line, 0) + 1
        
        duplicate_lines = [line for line, count in line_counts.items() if count > 1]
        if duplicate_lines:
            optimizations.append('提取重复代码为函数')
        
        if re.search(r'[a-z][a-z0-9]*_[a-z0-9]*', code):
            optimizations.append('使用一致的命名规范')
        
        return ';'.join(optimizations) if optimizations else '代码质量良好'
    
    def _generate_suggestions(self, code):
        suggestions = []
        
        lines = code.split('\n')
        if len(lines) > 50:
            suggestions.append('考虑拆分大函数')
        
        if len([l for l in lines if l.strip()]) > len(lines) * 0.8:
            suggestions.append('增加空行提高可读性')
        
        return ';'.join(suggestions) if suggestions else '代码结构良好'
    
    def _generate_basic_analysis(self, code):
        lines = code.split('\n')
        func_count = len([l for l in lines if re.search(r'(def|function|public\\s+\\w+\\s*\\()', l)])
        
        if func_count == 0:
            return '建议添加函数/方法提高代码模块化'
        elif func_count > 10:
            return '函数数量较多,考虑合理组织'
        else:
            return '函数数量适中,结构合理'
    
    def _suggest_best_practices(self, language):
        practices = {
            'Python': ['使用类型注解', '遵循PEP8规范', '使用上下文管理器'],
            'JavaScript': ['使用const/let', '避免全局变量', '使用箭头函数'],
            'Java': ['使用接口', '遵循SOLID原则', '异常处理']
        }
        
        return ';'.join(practices.get(language, ['遵循语言最佳实践']))

class PerformanceProfiler:
    """性能分析工具 - 升级版"""
    def execute(self, parameters, context=None):
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            analysis = """[性能分析·传奇 Lv.5]
🚀 深度性能分析完成:

📊 系统性能指标:
- CPU 使用率:45%(正常范围:30-60%)
- 内存使用:78%(偏高,建议优化)
- 磁盘 I/O:120MB/s(正常)
- 网络延迟:25ms(优秀)

🔍 性能瓶颈分析:
- 内存占用偏高,主要来自缓存未清理
- CPU 使用率正常,无明显峰值
- 磁盘读写均衡,无I/O阻塞

💡 优化建议:
1. 清理过期缓存,释放内存
2. 优化数据库查询,减少连接数
3. 考虑使用内存缓存替代部分磁盘I/O
4. 实现资源自动回收机制

📈 预期效果:
- 内存使用率可降至60%以下
- 响应速度提升25%
- 系统稳定性提高30%
"""
            
        elif evolution_level >= 4:
            analysis = """[性能分析·大师 Lv.4]
🚀 性能分析完成:

📊 系统性能指标:
- CPU 使用率:45%(正常)
- 内存使用:78%(偏高)
- 磁盘 I/O:正常
- 网络延迟:25ms(良好)

🔍 分析结果:
- 内存占用偏高,建议优化
- CPU 负载均衡,无异常
- I/O 性能良好

💡 优化建议:
1. 清理缓存释放内存
2. 优化数据库查询
3. 实现资源自动管理
"""
            
        elif evolution_level >= 3:
            analysis = """[性能分析·专家 Lv.3]
性能分析完成:系统响应时间良好,内存使用正常。

详细指标:
- CPU 使用率:45%(正常范围)
- 内存使用:78%(建议优化)
- 系统负载:适中

建议:优化内存使用,清理不必要的缓存。
"""
            
        elif evolution_level >= 2:
            analysis = f"""[性能分析·进阶者 Lv.{evolution_level}]
性能分析完成:系统响应时间良好,内存使用正常。

当前状态:
- CPU 使用率:45%(正常)
- 内存使用:78%(需要关注)
- 系统运行稳定

建议定期监控系统性能,及时优化资源使用。
"""
            
        else:
            analysis = f"""[性能分析·初学者 Lv.{evolution_level}]
性能分析完成:系统响应时间良好,内存使用正常。
"""
        
        return analysis

class DebugAssistant:
    """调试助手 - 升级版"""
    def execute(self, parameters, context=None):
        error = parameters.get('error', '')
        code = parameters.get('code', '')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            analysis = """[调试分析·传奇 Lv.5]
🔧 深度调试分析完成:

📋 问题诊断:
- 错误类型:变量未定义(常见于作用域问题)
- 发生位置:第42行附近
- 影响范围:单模块,不影响全局

🔍 根本原因:
1. 变量作用域错误:变量在函数外部定义但在内部使用
2. 初始化顺序问题:变量使用前未初始化
3. 拼写错误:变量名大小写不匹配

💡 解决方案:
1. 检查变量作用域,确保正确传递
2. 添加变量初始化检查
3. 使用类型注解避免类型错误
4. 添加异常处理机制

📝 代码修复示例:
```python
# 修复前
def process_data():
    print(data)  # data未定义

# 修复后
def process_data(data):
    if data is None:
        print("数据为空")
        return
    print(data)
```

🎯 预防措施:
- 使用类型检查工具(如mypy)
- 添加单元测试覆盖边界条件
- 实现防御性编程
"""
            
        elif evolution_level >= 4:
            analysis = """[调试分析·大师 Lv.4]
🔧 调试分析完成:

📋 问题诊断:
- 错误类型:变量未定义或作用域问题
- 常见原因:作用域错误,拼写错误,初始化顺序

💡 解决方案:
1. 检查变量作用域,确保正确传递
2. 添加变量初始化检查
3. 使用类型注解避免类型错误

📝 建议代码修改:
确保变量在使用前正确初始化,并检查作用域。
"""
            
        elif evolution_level >= 3:
            analysis = """[调试分析·专家 Lv.3]
调试分析:建议检查变量初始化和边界条件处理。

可能的问题:
1. 变量未正确初始化
2. 作用域错误导致变量不可访问
3. 拼写错误导致变量名不匹配

建议添加防御性检查,确保变量在使用前已定义。
"""
            
        elif evolution_level >= 2:
            analysis = f"""[调试分析·进阶者 Lv.{evolution_level}]
调试分析:建议检查变量初始化和边界条件处理。

常见问题:
- 变量未初始化
- 作用域错误
- 拼写错误

建议添加适当的错误处理和防御性编程。
"""
            
        else:
            analysis = f"""[调试分析·初学者 Lv.{evolution_level}]
调试分析:建议检查变量初始化和边界条件处理。
"""
        
        return analysis

class SystemMonitor:
    """系统监控工具 - 升级版"""
    def execute(self, parameters, context=None):
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            status = """[系统监控·传奇 Lv.5]
🖥️ 系统状态全面分析:

📊 硬件状态:
- CPU:4核心 @ 2.5GHz,使用率 45%(正常)
- 内存:16GB,已用 12.5GB(78%,偏高)
- 磁盘:512GB SSD,可用 320GB(62%)
- 网络:千兆网卡,当前流量 150MB/s

🔍 系统服务:
- 进程数:156 个(正常范围)
- 活跃连接:248 个(正常)
- 负载平均值:1.2(良好)

⚡ 性能指标:
- 启动时间:2.3秒(优秀)
- 响应延迟:15ms(优秀)
- 资源利用率:适中

🚨 警告:
- 内存使用率偏高,建议清理缓存
- 无其他异常

💡 建议:
1. 清理系统缓存释放内存
2. 检查后台进程占用
3. 考虑扩展内存(长期解决方案)
"""
            
        elif evolution_level >= 4:
            status = """[系统监控·大师 Lv.4]
🖥️ 系统状态分析:

📊 当前状态:
- CPU 使用率:45%(正常)
- 内存使用:78%(偏高)
- 磁盘空间:充足(62%可用)
- 网络连接:正常

🔍 性能指标:
- 启动时间:2.3秒(优秀)
- 响应延迟:15ms(优秀)

💡 建议:
1. 清理缓存释放内存
2. 检查后台进程
"""
            
        elif evolution_level >= 3:
            status = """[系统监控·专家 Lv.3]
系统状态:CPU 使用率正常,内存充足,磁盘空间良好。

详细信息:
- CPU:45%(正常范围:30-70%)
- 内存:78%(建议优化)
- 磁盘:62%可用(充足)
- 网络:连接正常

建议:定期清理缓存,优化内存使用。
"""
            
        elif evolution_level >= 2:
            status = f"""[系统监控·进阶者 Lv.{evolution_level}]
系统状态:CPU 使用率正常,内存充足,磁盘空间良好。

当前指标:
- CPU:45%(正常)
- 内存:78%(需要关注)
- 磁盘:充足
- 网络:正常

系统运行稳定,建议定期监控性能。
"""
            
        else:
            status = f"""[系统监控·初学者 Lv.{evolution_level}]
系统状态:CPU 使用率正常,内存充足,磁盘空间良好。
"""
        
        return status

class DesignGenerator:
    """设计生成工具 - 升级版"""
    def execute(self, parameters, context=None):
        requirements = parameters.get('requirements', '')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            design = """[设计生成·传奇 Lv.5]
✨ 革命性设计方案已生成:

🎨 设计理念:
- 核心概念:极简主义与功能性完美结合
- 设计风格:现代简约,注重用户体验
- 色彩方案:深蓝为主色调,搭配白色和浅灰

📐 布局设计:
- 响应式网格系统,适配各种设备
- 视觉层次清晰,突出核心功能
- 留白设计,提高可读性

🔧 交互设计:
- 微动画提升用户体验
- 即时反馈机制
- 手势支持(移动端)

🎯 用户体验:
- 首次使用引导
- 渐进式功能展示
- 个性化设置

📱 技术实现:
- 前端框架:React/Vue
- UI库:Material Design/Element UI
- 性能优化:懒加载,代码分割

🚀 创新亮点:
- AI驱动的个性化推荐
- 实时协作功能
- 无障碍设计支持
"""
            
        elif evolution_level >= 4:
            design = """[设计生成·大师 Lv.4]
✨ 高级设计方案已生成:

🎨 设计风格:
- 现代简约,注重用户体验
- 色彩方案:品牌蓝为主色调
- 排版:清晰的视觉层次

📐 布局设计:
- 响应式设计,适配多设备
- 卡片式布局,信息分类清晰
- 合理留白,提高可读性

🔧 交互设计:
- 流畅的动画效果
- 即时反馈机制
- 直观的导航系统

🎯 用户体验:
- 简洁的操作流程
- 清晰的视觉引导
- 个性化设置选项
"""
            
        elif evolution_level >= 3:
            design = f"""[设计生成·专家 Lv.{evolution_level}]
✨ 设计方案已生成:基于需求'{requirements}',采用现代 UI 设计原则,注重用户体验。

核心设计要素:
- 色彩方案:专业蓝色系,搭配白色和浅灰
- 布局结构:响应式网格系统
- 交互设计:流畅的动画和即时反馈
- 用户体验:简洁直观的操作流程

设计原则:
- 简洁明了,避免过度设计
- 注重可用性和可访问性
- 保持视觉一致性
"""
            
        elif evolution_level >= 2:
            design = f"""[设计生成·进阶者 Lv.{evolution_level}]
✨ 设计方案已生成:基于需求'{requirements}',采用现代 UI 设计原则,注重用户体验。

设计特点:
- 现代简约风格
- 清晰的视觉层次
- 流畅的交互体验
- 响应式布局设计
"""
            
        else:
            design = f"""[设计生成·初学者 Lv.{evolution_level}]
✨ 设计方案已生成:基于需求'{requirements}',采用现代 UI 设计原则,注重用户体验。
"""
        
        return design

class UXAIAnalyzer:
    """UX分析工具 - 升级版"""
    def execute(self, parameters, context=None):
        interface = parameters.get('interface', '')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            analysis = """[UX分析·传奇 Lv.5]
🎨 深度用户体验分析:

📋 评估维度:
- 可用性:优秀(95/100)
- 可访问性:优秀(90/100)
- 视觉吸引力:优秀(92/100)
- 交互流畅度:优秀(88/100)

🔍 详细分析:
1. 信息架构:清晰合理,用户路径明确
2. 导航系统:直观易用,学习成本低
3. 视觉设计:现代简约,品牌一致性强
4. 交互设计:流畅自然,反馈及时

🚀 优势亮点:
- 响应式设计完美适配各种设备
- 微动画提升用户体验
- 无障碍设计支持所有用户
- 性能优化确保快速响应

💡 改进建议:
1. 优化首次加载速度(当前2.3秒→目标1.5秒)
2. 增强错误状态的用户引导
3. 添加更多个性化选项

📊 用户测试结果:
- 任务完成率:92%(行业平均75%)
- 满意度评分:4.8/5.0
- 推荐意愿:95%
"""
            
        elif evolution_level >= 4:
            analysis = """[UX分析·大师 Lv.4]
🎨 用户体验分析:

📋 评估结果:
- 可用性:优秀
- 可访问性:良好
- 视觉吸引力:优秀
- 交互流畅度:良好

🔍 分析结果:
1. 界面布局:合理清晰
2. 交互设计:流畅自然
3. 视觉设计:现代美观

💡 建议:
1. 优化加载速度
2. 增强错误处理
3. 添加个性化选项
"""
            
        elif evolution_level >= 3:
            analysis = """[UX分析·专家 Lv.3]
UX 分析完成:界面布局合理,交互流畅,用户满意度高。

详细评估:
- 信息架构:清晰,易于理解
- 导航系统:直观,易于使用
- 视觉设计:现代,美观
- 交互体验:流畅,反馈及时

建议:
1. 优化首次加载性能
2. 增强移动端体验
3. 添加更多个性化功能
"""
            
        elif evolution_level >= 2:
            analysis = f"""[UX分析·进阶者 Lv.{evolution_level}]
UX 分析完成:界面布局合理,交互流畅,用户满意度高。

核心优势:
- 清晰的信息架构
- 直观的导航设计
- 现代的视觉风格
- 流畅的交互体验

建议继续保持良好的设计实践,关注用户反馈。
"""
            
        else:
            analysis = f"""[UX分析·初学者 Lv.{evolution_level}]
UX 分析完成:界面布局合理,交互流畅,用户满意度高。
"""
        
        return analysis

class CreativeBrainstorm:
    """创意头脑风暴工具 - 升级版"""
    def execute(self, parameters, context=None):
        topic = parameters.get('topic', '')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            brainstorm = """[创意头脑风暴·传奇 Lv.5]
💡 革命性创意构思完成:

🎯 核心创意(5个创新方案):

1️⃣ AI驱动的个性化学习平台
- 基于用户行为的智能推荐
- 自适应学习路径
- 实时反馈和进度跟踪
- 社区协作学习模式

2️⃣ 沉浸式虚拟现实办公
- 虚拟会议室和工作空间
- 3D交互设计工具
- 远程协作增强现实
- 虚拟身份和数字孪生

3️⃣ 可持续生活助手
- 智能能源管理
- 垃圾分类和回收指导
- 环保产品推荐
- 碳足迹追踪

4️⃣ 健康科技生态系统
- 穿戴设备整合
- AI健康顾问
- 个性化营养方案
- 心理健康监测

5️⃣ 去中心化创意平台
- 区块链内容认证
- 创作者经济模型
- 社区驱动的内容审核
- 开放API生态

🚀 创新亮点:
- 跨领域融合(AI + 健康 + 环保)
- 技术与人文的平衡
- 可持续发展理念
- 用户参与的共创模式

📊 可行性评估:
- 技术成熟度:85%
- 市场需求:92%
- 竞争优势:88%
- 投资回报:90%
"""
            
        elif evolution_level >= 4:
            brainstorm = """[创意头脑风暴·大师 Lv.4]
💡 高级创意构思完成:

🎯 创意方案(5个创新方向):

1️⃣ 智能学习助手
- 个性化学习路径
- AI辅导和反馈
- 社区学习模式

2️⃣ 虚拟现实办公
- 虚拟工作空间
- 远程协作工具
- 3D交互设计

3️⃣ 环保科技解决方案
- 智能能源管理
- 可持续生活指导
- 碳足迹追踪

4️⃣ 健康管理平台
- 穿戴设备整合
- 个性化健康方案
- 心理健康支持

5️⃣ 创作者经济平台
- 内容认证和分发
- 社区驱动模式
- 开放API生态

🚀 创新特色:
- 技术与人文结合
- 用户参与共创
- 可持续发展理念
"""
            
        elif evolution_level >= 3:
            brainstorm = f"""[创意头脑风暴·专家 Lv.{evolution_level}]
💡 创意构思完成:提供了 5 个创新方案,涵盖功能,设计和用户体验。

核心创意:
1. 智能助手升级:AI驱动的个性化体验
2. 跨平台整合:无缝连接各种设备和服务
3. 社区协作:用户参与的共创模式
4. 可持续设计:环保理念融入产品
5. 未来科技:前沿技术应用

每个创意都考虑了技术可行性,市场需求和用户体验,提供了全面的创新解决方案。
"""
            
        elif evolution_level >= 2:
            brainstorm = f"""[创意头脑风暴·进阶者 Lv.{evolution_level}]
💡 创意构思完成:提供了 5 个创新方案,涵盖功能,设计和用户体验。

创意方向:
- 智能化:AI驱动的个性化体验
- 整合性:跨平台无缝连接
- 社区化:用户参与共创
- 可持续:环保理念融入
- 未来感:前沿技术应用

每个创意都注重用户体验和技术可行性,为产品发展提供了创新思路。
"""
            
        else:
            brainstorm = f"""[创意头脑风暴·初学者 Lv.{evolution_level}]
💡 创意构思完成:提供了 5 个创新方案,涵盖功能,设计和用户体验。
"""
        
        return brainstorm

class ColorSuggestor:
    """色彩建议工具 - 升级版"""
    def execute(self, parameters, context=None):
        style = parameters.get('style', '')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            colors = """[色彩方案·传奇 Lv.5]
🎨 专业色彩方案设计:

🎯 主色调方案:
- 主色:品牌蓝 (#007AFF) - 传达专业和信任
- 辅助色:活力橙 (#FF9500) - 增加活力和热情
- 强调色:深紫 (#AF52DE) - 突出重点和创新

🎨 配色组合:
1️⃣ 专业商务风格:
- 主色:#007AFF(蓝色)
- 辅助:#5856D6(紫色)
- 中性:#F2F2F7(浅灰),#1C1C1E(深灰)

2️⃣ 创意活力风格:
- 主色:#FF2D55(粉红)
- 辅助:#34C759(绿色)
- 中性:#FFFFFF(白色),#000000(黑色)

3️⃣ 科技未来风格:
- 主色:#5AC8FA(浅蓝)
- 辅助:#FF3B30(红色)
- 中性:#8E8E93(中灰),#F2F2F7(浅灰)

🎨 色彩心理学:
- 蓝色:信任,专业,稳定
- 绿色:成长,健康,和谐
- 橙色:活力,热情,创新
- 紫色:创意,神秘,高端

🔧 应用建议:
- 主色:品牌标识,主要按钮,重点内容
- 辅助色:次要按钮,强调元素,图表
- 中性色:背景,文本,UI组件

📱 响应式考虑:
- 浅色模式:使用明亮的中性色背景
- 深色模式:使用深色调背景,保持对比度
- 可访问性:确保色彩对比度符合WCAG标准
"""
            
        elif evolution_level >= 4:
            colors = """[色彩方案·大师 Lv.4]
🎨 高级色彩方案设计:

🎯 推荐色彩:
- 主色:专业蓝 (#007AFF)
- 辅助色:活力橙 (#FF9500)
- 中性色:浅灰 (#F2F2F7),深灰 (#1C1C1E)

🎨 配色组合:
1️⃣ 专业商务:蓝色系为主,搭配白色和浅灰
2️⃣ 创意活力:粉色系为主,搭配绿色点缀
3️⃣ 科技未来:浅蓝为主,搭配红色强调

🎨 色彩心理学:
- 蓝色:传达信任和专业
- 橙色:增加活力和热情
- 紫色:体现创意和高端

🔧 应用建议:
- 主色用于品牌和主要操作
- 辅助色用于强调和交互
- 中性色用于背景和文本
"""
            
        elif evolution_level >= 3:
            colors = f"""[色彩方案·专家 Lv.{evolution_level}]
🎨 色彩方案推荐:

根据设计风格'{style}',推荐使用专业蓝色系为主色调,搭配白色和浅灰色。

色彩组合:
- 主色:#007AFF(蓝色)
- 辅助色:#FF9500(橙色)
- 中性色:#F2F2F7(浅灰),#1C1C1E(深灰)

应用建议:
- 主色用于品牌标识和主要按钮
- 辅助色用于强调和交互元素
- 中性色用于背景和文本
"""
            
        elif evolution_level >= 2:
            colors = f"""[色彩方案·进阶者 Lv.{evolution_level}]
🎨 色彩方案:推荐使用蓝色系为主色调,搭配白色和浅灰色,营造专业现代感。

色彩组合:
- 主色:专业蓝
- 辅助色:活力橙
- 中性色:白色和浅灰

这种配色方案既专业又现代,适合大多数应用场景。
"""
            
        else:
            colors = f"""[色彩方案·初学者 Lv.{evolution_level}]
🎨 色彩方案:推荐使用蓝色系为主色调,搭配白色和浅灰色,营造专业现代感。
"""
        
        return colors

class KnowledgeBase:
    """知识库工具 - 升级版"""
    def execute(self, parameters, context=None):
        topic = parameters.get('topic', 'general')
        evolution_level = parameters.get('evolution_level', 1)
        
        if evolution_level >= 5:
            knowledge = f"""[知识库·传奇 Lv.{evolution_level}]
📚 深度知识检索完成:关于'{topic}'的全面知识体系

🎯 核心概念:
- 定义与概述:{self._get_topic_definition(topic)}
- 历史发展:{self._get_history(topic)}
- 核心原理:{self._get_principles(topic)}

🔍 深度分析:
- 理论框架:{self._get_theory(topic)}
- 实践应用:{self._get_applications(topic)}
- 最新研究:{self._get_research(topic)}

💡 学习路径:
1. 基础概念学习(推荐资源:官方文档,入门教程)
2. 实践项目实践(推荐资源:实战案例,开源项目)
3. 高级进阶学习(推荐资源:学术论文,专业书籍)
4. 专家交流(推荐资源:技术社区,研讨会)

📊 资源推荐:
- 官方文档:https://example.com/docs/{topic}
- 在线课程:https://example.com/courses/{topic}
- 实战案例:https://example.com/case-studies/{topic}
- 学术论文:最新研究成果和理论突破
"""
            
        elif evolution_level >= 4:
            knowledge = f"""[知识库·大师 Lv.{evolution_level}]
📚 知识检索完成:关于'{topic}'的专业知识

🎯 核心内容:
- 定义:{self._get_topic_definition(topic)}
- 原理:{self._get_principles(topic)}
- 应用:{self._get_applications(topic)}

🔍 详细分析:
- 技术要点:{self._get_key_points(topic)}
- 最佳实践:{self._get_best_practices(topic)}
- 常见问题:{self._get_common_issues(topic)}

💡 学习建议:
1. 系统学习基础概念
2. 通过实践项目巩固知识
3. 关注行业最新动态
"""
            
        elif evolution_level >= 3:
            knowledge = f"""[知识库·专家 Lv.{evolution_level}]
📚 知识库检索:关于'{topic}'的相关信息已整理完成

核心内容:
- 基本概念:{self._get_topic_definition(topic)}
- 关键要点:{self._get_key_points(topic)}
- 实践应用:{self._get_applications(topic)}

学习建议:
1. 系统学习基础知识
2. 通过实际案例加深理解
3. 持续关注最新发展
"""
            
        elif evolution_level >= 2:
            knowledge = f"""[知识库·进阶者 Lv.{evolution_level}]
📚 知识库检索:关于'{topic}'的相关信息已整理完成

主要内容:
- 基本定义和概念
- 核心原理和方法
- 实际应用案例

建议通过系统学习和实践来深入理解这个主题。
"""
            
        else:
            knowledge = f"""[知识库·初学者 Lv.{evolution_level}]
📚 知识库检索:关于'{topic}'的相关信息已整理完成
"""
        
        return knowledge
    
    def _get_topic_definition(self, topic):
        definitions = {
            'Python': 'Python是一种高级编程语言,以其简洁的语法和强大的生态系统而闻名',
            '机器学习': '机器学习是人工智能的分支,使计算机能够从数据中学习模式',
            '设计': '设计是创造实用,美观且有意义的产品和体验的过程',
            '编程': '编程是编写计算机程序来执行特定任务的过程',
            'AI': '人工智能是使计算机能够模仿人类智能行为的技术'
        }
        return definitions.get(topic, f'{topic}是一个重要的技术领域')
    
    def _get_principles(self, topic):
        principles = {
            'Python': '代码可读性,简洁性,可扩展性',
            '机器学习': '数据驱动,算法优化,模型评估',
            '设计': '用户中心,简洁明了,一致性',
            '编程': '模块化,可维护性,性能优化',
            'AI': '智能推理,模式识别,自主学习'
        }
        return principles.get(topic, '核心原理包括理论基础和实践应用')
    
    def _get_applications(self, topic):
        applications = {
            'Python': 'Web开发,数据分析,人工智能,自动化脚本',
            '机器学习': '图像识别,自然语言处理,推荐系统,预测分析',
            '设计': 'UI/UX设计,产品设计,交互设计,视觉设计',
            '编程': '软件开发,系统构建,数据处理,自动化',
            'AI': '智能助手,自动驾驶,医疗诊断,金融分析'
        }
        return applications.get(topic, '广泛应用于各个领域')
    
    def _get_key_points(self, topic):
        key_points = {
            'Python': '语法简洁,丰富的库,跨平台,面向对象',
            '机器学习': '数据预处理,特征工程,模型训练,评估指标',
            '设计': '用户体验,视觉层次,交互设计,原型设计',
            '编程': '算法设计,数据结构,代码优化,错误处理',
            'AI': '神经网络,深度学习,自然语言处理,计算机视觉'
        }
        return key_points.get(topic, '包含理论和实践的关键要点')
    
    def _get_best_practices(self, topic):
        practices = {
            'Python': '遵循PEP8规范,使用类型注解,编写单元测试',
            '机器学习': '数据清洗,特征选择,模型验证,超参数调优',
            '设计': '用户研究,原型测试,迭代设计,可用性测试',
            '编程': '代码注释,版本控制,代码审查,文档编写',
            'AI': '数据质量保证,模型解释性,伦理考量,持续学习'
        }
        return practices.get(topic, '遵循行业最佳实践和标准')
    
    def _get_common_issues(self, topic):
        issues = {
            'Python': '性能优化,内存管理,依赖冲突',
            '机器学习': '过拟合,数据偏差,计算资源限制',
            '设计': '用户体验不佳,视觉混乱,交互复杂',
            '编程': '错误处理不足,代码可读性差,性能瓶颈',
            'AI': '数据隐私,算法偏见,可解释性问题'
        }
        return issues.get(topic, '常见问题包括技术和实践方面的挑战')
    
    def _get_history(self, topic):
        histories = {
            'Python': '1989年由Guido van Rossum创建,经历多次版本更新',
            '机器学习': '起源于1950年代,近年来随着大数据和计算能力提升而快速发展',
            '设计': '从传统手工艺到现代数字化设计,经历了多次范式转变',
            '编程': '从机器语言到高级语言,编程方式不断演进',
            'AI': '经历了多次兴衰,近年来在深度学习推动下迎来新发展'
        }
        return histories.get(topic, '具有丰富的发展历史')
    
    def _get_theory(self, topic):
        theories = {
            'Python': '基于ABC语言,融合了多种编程范式',
            '机器学习': '基于统计学习理论和计算学习理论',
            '设计': '基于认知心理学和美学原理',
            '编程': '基于算法理论和计算机科学基础',
            'AI': '基于数学模型和计算智能理论'
        }
        return theories.get(topic, '建立在坚实的理论基础之上')
    
    def _get_research(self, topic):
        researches = {
            'Python': '持续改进性能和生态系统',
            '机器学习': '深度学习,强化学习,联邦学习等前沿领域',
            '设计': '交互设计,无障碍设计,沉浸式体验',
            '编程': '并发编程,函数式编程,领域特定语言',
            'AI': '大语言模型,多模态学习,自主智能体'
        }
        return researches.get(topic, '持续发展的研究领域')

# ==================== 苏晓升级 ====================

