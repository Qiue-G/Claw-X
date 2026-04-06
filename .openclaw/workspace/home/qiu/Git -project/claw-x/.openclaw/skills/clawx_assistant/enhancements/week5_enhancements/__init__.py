"""
Week 5 增强模块完整实现

包含:
- security_v2: Bash 安全 v2 (33 个检查模式)
- week5_file_tools: 文件操作 (5 个工具)
- week5_git_tools: Git 扩展 (4 个工具)
- week5_system_tools: 系统工具 (6 个工具)
- tool_orchestrator: 工具编排器 (Day 4)
"""

from .security_v2 import (
    ENHANCED_SECURITY_CHECKS,
    enhanced_security_check,
    bash_command_handler_enhanced_v2,
    get_security_summary,
    RiskLevel
)

HAS_WEEK5 = True