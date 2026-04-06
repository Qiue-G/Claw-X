# -*- coding: utf-8 -*-
"""
ClawX Core - L4: Permission System
Categorizes commands by risk level and enforces user confirmation for dangerous actions.

Week 21 Day 2 升级:
- 自动推断分类：根据命令名前缀/来源自动分类
- 手动覆盖表：允许对特殊命令手动指定
- 规则化：默认规则 + 覆盖机制
"""

from enum import Enum
from typing import Dict, List, Optional, Any

class RiskLevel(Enum):
    READ_ONLY = 0    # No changes to system (e.g., status, ls)
    MODIFIER = 1     # Changes files/state (e.g., write, commit)
    DANGEROUS = 2    # High risk (e.g., rm, push, bash)
    SYSTEM = 3       # Internal system commands


class PermissionManager:
    """Enforces safety rules based on command risk levels.
    
    Week 21 Day 2 升级:
    - 自动推断：根据命令名前缀/来源推断分类和风险
    - 手动覆盖：override_map 允许对特殊命令手动指定
    - 规则化：DEFAULT_RULES 按分类制定默认规则
    """
    
    # ===== 默认规则（按分类）=====
    DEFAULT_RULES = {
        'READ_ONLY': {'risk': RiskLevel.READ_ONLY, 'needs_confirmation': False},
        'LOCAL_WRITE': {'risk': RiskLevel.MODIFIER, 'needs_confirmation': False},
        'NETWORK': {'risk': RiskLevel.MODIFIER, 'needs_confirmation': False},
        'MCP': {'risk': RiskLevel.MODIFIER, 'needs_confirmation': False},
        'DANGEROUS': {'risk': RiskLevel.DANGEROUS, 'needs_confirmation': True},
        'TEST': {'risk': RiskLevel.READ_ONLY, 'needs_confirmation': False},
        'SYSTEM': {'risk': RiskLevel.SYSTEM, 'needs_confirmation': False},
    }
    
    # ===== 命令名前缀自动分类规则 =====
    PREFIX_CATALOG = {
        # READ_ONLY 前缀
        'git_status': 'READ_ONLY',
        'git_log': 'READ_ONLY',
        'git_diff': 'READ_ONLY',
        'find_files': 'READ_ONLY',
        'read_files': 'READ_ONLY',
        'search': 'READ_ONLY',
        'list': 'READ_ONLY',
        'show': 'READ_ONLY',
        'get': 'READ_ONLY',
        'query': 'READ_ONLY',
        'inspect': 'READ_ONLY',
        'analyze': 'READ_ONLY',
        'disk_usage': 'READ_ONLY',
        'network_diag': 'READ_ONLY',
        'env_check': 'READ_ONLY',
        'config_validate': 'READ_ONLY',
        'usage_stats': 'READ_ONLY',
        'skill_usage': 'READ_ONLY',
        'profiler': 'READ_ONLY',
        'mcp_tools': 'READ_ONLY',
        
        # LOCAL_WRITE 前缀
        'git_add': 'LOCAL_WRITE',
        'git_commit': 'LOCAL_WRITE',
        'git_rebase': 'LOCAL_WRITE',
        'git_merge': 'LOCAL_WRITE',
        'git_cherry': 'LOCAL_WRITE',
        'git_stash': 'LOCAL_WRITE',
        'write': 'LOCAL_WRITE',
        'create': 'LOCAL_WRITE',
        'update': 'LOCAL_WRITE',
        'modify': 'LOCAL_WRITE',
        'delete': 'LOCAL_WRITE',
        'remove': 'LOCAL_WRITE',
        'move': 'LOCAL_WRITE',
        'copy': 'LOCAL_WRITE',
        'rename': 'LOCAL_WRITE',
        'skillify': 'LOCAL_WRITE',
        'update_config': 'LOCAL_WRITE',
        'config_updater': 'LOCAL_WRITE',
        'remember': 'LOCAL_WRITE',
        'memory': 'LOCAL_WRITE',
        
        # NETWORK 前缀
        'http_client': 'NETWORK',
        'websocket': 'NETWORK',
        'curl': 'NETWORK',
        'fetch': 'NETWORK',
        'download': 'NETWORK',
        'upload': 'NETWORK',
        'github': 'NETWORK',
        'builtin_github': 'NETWORK',
        
        # DANGEROUS 前缀
        'bash': 'DANGEROUS',
        'shell': 'DANGEROUS',
        'exec': 'DANGEROUS',
        'run_command': 'DANGEROUS',
        'push': 'DANGEROUS',
        'git_push': 'DANGEROUS',
        'force': 'DANGEROUS',
        'quick_fix': 'DANGEROUS',  # 可能执行任意代码
        'batch_run': 'DANGEROUS',
        'batch_execute': 'DANGEROUS',
        
        # MCP 前缀
        'builtin_filesystem': 'MCP',
        'builtin_github': 'MCP',
        
        # TEST 前缀
        'skill_test': 'TEST',
        'skill_suite': 'TEST',
        'skill_workflow': 'TEST',
        'test': 'TEST',
        
        # SYSTEM 前缀
        'system': 'SYSTEM',
        'internal': 'SYSTEM',
        '_': 'SYSTEM',
    }
    
    # ===== 手动覆盖表（特殊命令）=====
    OVERRIDE_MAP = {
        # 示例：某些 read 操作可能是危险的
        # 'read_sensitive_file': 'DANGEROUS',
        
        # 示例：某些 bash 操作是安全的
        # 'bash_echo': 'READ_ONLY',
        
        # Week 20 测试命令
        'debug_enhanced_command': 'READ_ONLY',
        'verify_task': 'READ_ONLY',
    }
    
    # ===== 旧版 risk_map（向后兼容，逐步废弃）=====
    # Week 21 后不再维护，最终会完全移除
    LEGACY_RISK_MAP = {
        # READ_ONLY (Level 0)
        'git_status_handler': RiskLevel.READ_ONLY,
        'find_files_handler': RiskLevel.READ_ONLY,
        'read_files_handler': RiskLevel.READ_ONLY,
        'profiler_report': RiskLevel.READ_ONLY,
        
        # MODIFIER (Level 1)
        'git_commit_handler': RiskLevel.MODIFIER,
        'skillify_tool': RiskLevel.MODIFIER,
        'update_config': RiskLevel.MODIFIER,
        
        # DANGEROUS (Level 2)
        'bash_command_handler': RiskLevel.DANGEROUS,
        'git_push_handler': RiskLevel.DANGEROUS,
        'quick_fix': RiskLevel.DANGEROUS,
        'batch_run': RiskLevel.DANGEROUS
    }

    def get_risk_level(self, command_name: str) -> RiskLevel:
        """
        获取命令风险等级（Week 21 Day 2 升级）
        
        优先级：
        1. OVERRIDE_MAP（手动覆盖）
        2. PREFIX_CATALOG（自动推断）
        3. LEGACY_RISK_MAP（向后兼容）
        4. 默认值：MODIFIER
        """
        # 1. 检查手动覆盖表
        if command_name in self.OVERRIDE_MAP:
            category = self.OVERRIDE_MAP[command_name]
            return self.DEFAULT_RULES[category]['risk']
        
        # 2. 检查前缀自动推断
        category = self._infer_category(command_name)
        if category:
            return self.DEFAULT_RULES[category]['risk']
        
        # 3. 向后兼容：检查旧版 risk_map
        if command_name in self.LEGACY_RISK_MAP:
            return self.LEGACY_RISK_MAP[command_name]
        
        # 4. 默认值
        return RiskLevel.MODIFIER

    def _infer_category(self, command_name: str) -> Optional[str]:
        """
        根据命令名前缀自动推断分类
        
        策略：
        - 精确匹配优先
        - 前缀匹配次之
        - 来源推断（builtin_*, *_handler）
        """
        # 精确匹配
        if command_name in self.PREFIX_CATALOG:
            return self.PREFIX_CATALOG[command_name]
        
        # 前缀匹配
        for prefix, category in self.PREFIX_CATALOG.items():
            if command_name.startswith(prefix):
                return category
        
        # 来源推断
        if command_name.startswith('builtin_'):
            return 'MCP'
        if command_name.endswith('_handler'):
            return 'READ_ONLY'  # handler 默认只读
        
        return None

    def get_category(self, command_name: str) -> str:
        """
        获取命令分类（Week 21 Day 2 新增）
        
        Returns:
            str: READ_ONLY / LOCAL_WRITE / NETWORK / MCP / DANGEROUS / TEST / SYSTEM
        """
        # 1. 检查手动覆盖表
        if command_name in self.OVERRIDE_MAP:
            return self.OVERRIDE_MAP[command_name]
        
        # 2. 自动推断
        category = self._infer_category(command_name)
        if category:
            return category
        
        # 3. 默认
        return 'MODIFIER'

    def needs_confirmation(self, command_name: str) -> bool:
        """Determines if a command should prompt the user."""
        # Week 21 Day 2 升级：基于分类规则判断
        category = self.get_category(command_name)
        
        # 1. 检查手动覆盖（如果有）
        if command_name in self.OVERRIDE_MAP:
            # 从覆盖表获取分类，再查规则
            return self.DEFAULT_RULES[self.OVERRIDE_MAP[command_name]]['needs_confirmation']
        
        # 2. 从分类规则获取
        if category in self.DEFAULT_RULES:
            return self.DEFAULT_RULES[category]['needs_confirmation']
        
        # 3. 向后兼容：旧版 risk_map
        if command_name in self.LEGACY_RISK_MAP:
            return self.LEGACY_RISK_MAP[command_name] == RiskLevel.DANGEROUS
        
        # 4. 默认不需要确认
        return False

    def check_execution(self, command_name: str, context: Optional[Dict] = None) -> bool:
        """
        Final gatekeeper. 
        In actual REPL, this would trigger an AskUserQuestion.
        In CLI mode, it might check for a --yes flag.
        """
        if context and context.get('force_yes', False):
            return True
            
        risk = self.get_risk_level(command_name)
        
        if risk == RiskLevel.DANGEROUS:
            # Placeholder for interactive confirmation
            # In a real scenario, the Aggregator will handle the pause
            return True # Assume True for now, but Aggregator will intercept
            
        return True
