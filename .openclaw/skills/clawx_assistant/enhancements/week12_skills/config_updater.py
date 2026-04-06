"""---
---
name: config_updater
version: "1.0.0"
description: config_updater 技能
author: ClawX Team
tags: ["config_updater"]
commands: ["update_config"]
---"""

# -*- coding: utf-8 -*-
"""
Week 12: 配置更新器
功能：动态更新运行时配置
支持作用域：
  - runtime: 即时生效（仅当前会话）
  - persistent: 持久化（写入 config.yaml，重启保留）
"""

import os
import yaml
from typing import Dict, Any, Optional


class ConfigUpdater:
    """配置更新器"""
    
    def __init__(self, config_path: str = None):
        """
        初始化配置更新器
        
        Args:
            config_path: 配置文件路径，默认为 config/system_config.yaml
        """
        if config_path is None:
            # 默认配置文件路径
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_path = os.path.join(base_dir, 'config', 'system_config.yaml')
        else:
            self.config_path = config_path
        
        self.runtime_config = {}  # 运行时配置（内存级）
        self.persistent_config = {}  # 持久化配置
    
    def load_config(self) -> Dict:
        """
        加载配置文件
        
        Returns:
            配置字典
        """
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.persistent_config = yaml.safe_load(f) or {}
        else:
            self.persistent_config = {}
        
        return self.persistent_config
    
    def update_key(self, key: str, value: Any, scope: str = 'persistent') -> Dict:
        """
        更新单个配置项
        
        Args:
            key: 配置键（支持点号分隔，如 "system.log_level"）
            value: 配置值
            scope: 作用域（runtime/persistent）
            
        Returns:
            更新结果
        """
        result = {
            'success': False,
            'key': key,
            'value': value,
            'scope': scope,
            'old_value': None,
            'message': ''
        }
        
        try:
            # 加载配置
            self.load_config()
            
            # 解析键路径
            keys = key.split('.')
            
            if scope == 'runtime':
                # 运行时配置（仅内存）
                old_value = self._get_nested_value(self.runtime_config, keys)
                self._set_nested_value(self.runtime_config, keys, value)
                result['old_value'] = old_value
                result['success'] = True
                result['message'] = f'配置 {key} 已更新（运行时，重启后失效）'
            
            elif scope == 'persistent':
                # 持久化配置
                old_value = self._get_nested_value(self.persistent_config, keys)
                self._set_nested_value(self.persistent_config, keys, value)
                
                # 保存到文件
                self._save_config()
                
                # 同步到运行时配置
                self._set_nested_value(self.runtime_config, keys, value)
                
                result['old_value'] = old_value
                result['success'] = True
                result['message'] = f'配置 {key} 已更新（已持久化）'
            
            else:
                result['message'] = f'未知的作用域：{scope}，支持 runtime/persistent'
            
        except Exception as e:
            result['message'] = f'更新失败：{str(e)}'
            result['error'] = str(e)
        
        return result
    
    def update_file(self, config_file: str, scope: str = 'persistent') -> Dict:
        """
        从文件批量更新配置
        
        Args:
            config_file: 配置文件路径
            scope: 作用域（runtime/persistent）
            
        Returns:
            更新结果
        """
        result = {
            'success': False,
            'updated_keys': [],
            'message': ''
        }
        
        try:
            # 加载新配置
            if not os.path.exists(config_file):
                result['message'] = f'配置文件不存在：{config_file}'
                return result
            
            with open(config_file, 'r', encoding='utf-8') as f:
                new_config = yaml.safe_load(f) or {}
            
            # 加载当前配置
            self.load_config()
            
            if scope == 'runtime':
                # 运行时更新
                self.runtime_config.update(new_config)
                result['updated_keys'] = list(new_config.keys())
                result['success'] = True
                result['message'] = f'已从 {config_file} 更新配置（运行时）'
            
            elif scope == 'persistent':
                # 持久化更新
                self.persistent_config.update(new_config)
                self._save_config()
                
                # 同步到运行时配置
                self.runtime_config.update(new_config)
                
                result['updated_keys'] = list(new_config.keys())
                result['success'] = True
                result['message'] = f'已从 {config_file} 更新配置（已持久化）'
            
            else:
                result['message'] = f'未知的作用域：{scope}'
        
        except Exception as e:
            result['message'] = f'批量更新失败：{str(e)}'
            result['error'] = str(e)
        
        return result
    
    def show_config(self, key: str = None) -> Dict:
        """
        显示配置
        
        Args:
            key: 配置键（可选，不传则显示所有配置）
            
        Returns:
            配置信息
        """
        result = {
            'success': False,
            'config': {},
            'message': ''
        }
        
        try:
            self.load_config()
            
            # 合并运行时配置和持久化配置
            merged_config = self.persistent_config.copy()
            merged_config.update(self.runtime_config)
            
            if key:
                # 显示指定配置
                keys = key.split('.')
                value = self._get_nested_value(merged_config, keys)
                result['config'] = {key: value}
                result['message'] = f'配置 {key} = {value}'
            else:
                # 显示所有配置
                result['config'] = merged_config
                result['message'] = f'共加载 {len(merged_config)} 个配置项'
            
            result['success'] = True
        
        except Exception as e:
            result['message'] = f'显示配置失败：{str(e)}'
            result['error'] = str(e)
        
        return result
    
    def dry_run(self, key: str, value: Any) -> Dict:
        """
        预览配置变更（不应用）
        
        Args:
            key: 配置键
            value: 配置值
            
        Returns:
            预览结果
        """
        result = {
            'success': True,
            'key': key,
            'new_value': value,
            'old_value': None,
            'will_change': False,
            'message': ''
        }
        
        try:
            self.load_config()
            
            # 获取旧值
            keys = key.split('.')
            old_value = self._get_nested_value(self.persistent_config, keys)
            result['old_value'] = old_value
            
            # 判断是否变化
            result['will_change'] = (old_value != value)
            
            if result['will_change']:
                result['message'] = f'配置 {key} 将从 {old_value} 更新为 {value}'
            else:
                result['message'] = f'配置 {key} 值未变化，无需更新'
        
        except Exception as e:
            result['success'] = False
            result['message'] = f'预览失败：{str(e)}'
            result['error'] = str(e)
        
        return result
    
    def _get_nested_value(self, config: Dict, keys: list) -> Any:
        """
        获取嵌套配置值
        
        Args:
            config: 配置字典
            keys: 键列表
            
        Returns:
            配置值
        """
        current = config
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        return current
    
    def _set_nested_value(self, config: Dict, keys: list, value: Any):
        """
        设置嵌套配置值
        
        Args:
            config: 配置字典
            keys: 键列表
            value: 配置值
        """
        current = config
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[keys[-1]] = value
    
    def _save_config(self):
        """保存配置到文件"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.persistent_config, f, default_flow_style=False, allow_unicode=True)


def update_config_command(args, context) -> Dict:
    """
    update_config 命令处理函数
    
    Args:
        args: 命令参数
        context: 上下文
        
    Returns:
        执行结果
    """
    key = args.get('key', None)
    value = args.get('value', None)
    config_file = args.get('file', None)
    scope = args.get('scope', 'persistent')
    dry_run_flag = args.get('dry_run', False)
    show_flag = args.get('show', False)
    
    # 创建配置更新器
    updater = ConfigUpdater()
    
    try:
        # 显示配置
        if show_flag:
            result = updater.show_config(key)
            return {
                'status': 'success' if result['success'] else 'error',
                'config': result['config'],
                'message': result['message']
            }
        
        # 预览变更
        if dry_run_flag:
            if not key or value is None:
                return {
                    'status': 'error',
                    'message': '预览模式需要指定 --key 和 --value'
                }
            
            result = updater.dry_run(key, value)
            return {
                'status': 'success' if result['success'] else 'error',
                'preview': result,
                'message': result['message']
            }
        
        # 从文件批量更新
        if config_file:
            result = updater.update_file(config_file, scope)
            return {
                'status': 'success' if result['success'] else 'error',
                'updated_keys': result.get('updated_keys', []),
                'message': result['message']
            }
        
        # 更新单个配置
        if key and value is not None:
            result = updater.update_key(key, value, scope)
            return {
                'status': 'success' if result['success'] else 'error',
                'key': result['key'],
                'value': result['value'],
                'old_value': result.get('old_value'),
                'scope': result['scope'],
                'message': result['message']
            }
        
        # 参数不足
        return {
            'status': 'error',
            'message': '请指定配置项（--key 和 --value）或配置文件（--file）',
            'examples': [
                'update_config --key "system.log_level" --value "DEBUG"',
                'update_config --file config.yaml',
                'update_config --show',
                'update_config --key "system.log_level" --dry-run'
            ]
        }
    
    except Exception as e:
        return {
            'status': 'error',
            'message': f'配置更新失败：{str(e)}',
            'error': str(e)
        }


# 导出函数
def apply_week12_config(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    应用 Week 12 config 补丁
    
    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类
        EnhancedYunisi_class: EnhancedYunisi 类
    """
    print("  ⚙️ 应用 updateConfig 补丁...")
    
    # 为两个 Agent 注册 update_config 命令
    for agent_class in [EnhancedSuXiao_class, EnhancedYunisi_class]:
        if hasattr(agent_class, 'command_system'):
            agent_class.command_system.register_command(
                'update_config',
                update_config_command,
                description='动态更新运行时配置',
                examples=[
                    'update_config --key "system.log_level" --value "DEBUG"',
                    'update_config --file config.yaml',
                    'update_config --scope runtime',
                    'update_config --show',
                    'update_config --key "system.log_level" --dry-run'
                ]
            )
    
    print("  ✅ update_config 命令已注册")
    return True
