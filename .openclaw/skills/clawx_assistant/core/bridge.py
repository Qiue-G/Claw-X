# -*- coding: utf-8 -*-
"""
ClawX Core - L7: Bridge Manager (v2.0 - Week 21: 多模式一致)
Handles switching between different execution modes (Interactive, CLI, Server).

Week 21 Day 3 升级:
- ONESHOT 模式：输出完整 Contract v1 JSON（包含 success/output/error/error_code/data/meta）
- INTERACTIVE 模式：输出人类可读文本格式
- 统一退出码规则：success→exit 0, failure→exit 1
- 支持 Contract v1 meta 扩展字段（category/risk/trace_id）
"""

import json
import os
import sys
from enum import Enum
from typing import Dict, List, Optional, Any


class ExecutionMode(Enum):
    """执行模式枚举"""
    INTERACTIVE = "interactive"  # 标准 REPL（聊天模式）
    ONESHOT = "oneshot"          # 单次命令执行（CLI 模式）
    SERVER = "server"            # 远程 API/MCP 服务端模式
    BATCH = "batch"              # 批量文件执行


class BridgeManager:
    """
    输入/输出流协调器（基于执行模式）
    
    Week 21 Day 3 职责:
    - 格式化 Contract v1 输出（ONESHOT JSON / INTERACTIVE 文本）
    - 计算退出码（基于 success 和 error_code）
    - 统一错误信息展示
    """

    def __init__(self, mode: ExecutionMode = ExecutionMode.INTERACTIVE):
        self.mode = mode
        self.config = {}

    def set_mode(self, mode: ExecutionMode):
        """切换执行模式"""
        self.mode = mode

    def get_input_stream(self):
        """标准化输入源"""
        if self.mode == ExecutionMode.INTERACTIVE:
            return sys.stdin
        return None

    def format_output(self, result: Any) -> str:
        """
        根据目标模式格式化结果（Week 21 Day 3 升级版）
        
        Args:
            result: CommandAggregator.execute_contract() 返回的 Contract v1 dict
            
        Returns:
            str: 格式化后的字符串
            
        Examples:
            >>> bridge = BridgeManager(ExecutionMode.ONESHOT)
            >>> contract = {'success': True, 'output': '...', ...}
            >>> print(bridge.format_output(contract))
            {"success": true, "output": "...", ...}
            
            >>> bridge = BridgeManager(ExecutionMode.INTERACTIVE)
            >>> print(bridge.format_output(contract))
            ✅ Success: ...
        """
        if not isinstance(result, dict):
            return str(result)

        is_contract_v1 = all(key in result for key in ['success', 'output', 'meta'])
        
        if self.mode == ExecutionMode.ONESHOT:
            return self._format_oneshot(result, is_contract_v1)
        
        elif self.mode == ExecutionMode.INTERACTIVE:
            return self._format_interactive(result, is_contract_v1)
        
        elif self.mode == ExecutionMode.SERVER:
            return self._format_server(result, is_contract_v1)
        
        elif self.mode == ExecutionMode.BATCH:
            return self._format_batch(result, is_contract_v1)

        return str(result)

    def _format_oneshot(self, result: Dict, is_contract_v1: bool) -> str:
        """
        ONESHOT 模式格式化（CLI/脚本调用）
        
        输出完整 Contract v1 JSON，包含所有字段：
        - success, output, error, error_code, data, meta
        - meta.trace_id, meta.duration_ms, meta.cached, meta.command
        - meta.category, meta.risk (Day 2 新增)
        """
        if not is_contract_v1:
            return json.dumps(result, ensure_ascii=False, indent=2)

        contract = self._sanitize_for_json(result)
        return json.dumps(contract, ensure_ascii=False, indent=2)

    def _format_interactive(self, result: Dict, is_contract_v1: bool) -> str:
        """
        INTERACTIVE 模式格式化（人类可读）
        
        显示关键信息，隐藏技术细节：
        - 成功时显示 output
        - 失败时显示 error + 错误码提示
        - 额外显示 category/risk 信息（如果存在）
        """
        if not is_contract_v1:
            return str(result.get('output', result))

        lines = []
        success = result.get('success', False)
        meta = result.get('meta', {})

        if success:
            output = result.get('output', '')
            if output:
                lines.append(f"✅ {output}")
            else:
                lines.append("✅ 命令执行成功")

            category = meta.get('category')
            risk = meta.get('risk')
            if category and risk:
                lines.append(f"   📊 分类: {category} | 风险: {risk}")

            duration_ms = meta.get('duration_ms')
            if duration_ms is not None:
                lines.append(f"   ⏱️ 耗时: {duration_ms}ms")

            cached = meta.get('cached')
            if cached:
                lines.append("   🔄 缓存命中")

        else:
            error = result.get('error', '未知错误')
            error_code = result.get('error_code')

            lines.append(f"❌ 错误: {error}")

            if error_code:
                error_desc = self._get_error_description(error_code)
                lines.append(f"   🔢 错误码: {error_code} ({error_desc})")

            command = meta.get('command')
            if command:
                lines.append(f"   📝 命令: {command}")

            needs_confirmation = meta.get('needs_confirmation')
            if needs_confirmation:
                lines.append("   ⚠️ 此命令需要确认（使用 --yes/--confirmed 跳过）")

        return "\n".join(lines)

    def _format_server(self, result: Dict, is_contract_v1: bool) -> str:
        """
        SERVER 模式格式化（API/MCP 响应）
        
        Week 21 预留：未来用于 HTTP/MCP server
        当前与 ONESHOT 相同（JSON 格式）
        """
        return self._format_oneshot(result, is_contract_v1)

    def _format_batch(self, result: Dict, is_contract_v1: bool) -> str:
        """
        BATCH 模式格式化（批量执行）
        
        紧凑格式，适合日志和批量处理
        """
        if not is_contract_v1:
            return json.dumps(result, ensure_ascii=False)

        compact = {
            'success': result.get('success'),
            'cmd': result.get('meta', {}).get('command'),
            'code': result.get('error_code'),
        }
        return json.dumps(compact, ensure_ascii=False)

    def get_exit_code(self, result: Any) -> int:
        """
        计算进程退出码（Week 21 Day 3 新增）
        
        规则：
        - success=True → exit 0（成功）
        - success=False → exit 1（通用失败）
        - 特殊错误码映射（可选）：
          - 1001（参数非法）→ exit 2
          - 2003（未确认）→ exit 3
          - 3001（命令不存在）→ exit 4
          - 4002（超时）→ exit 5
        
        Args:
            result: CommandAggregator.execute_contract() 返回的结果
            
        Returns:
            int: 退出码（0=成功，非0=失败）
        """
        if not isinstance(result, dict):
            return 1

        is_contract_v1 = 'success' in result and 'meta' in result

        if is_contract_v1 and result.get('success'):
            return 0

        error_code = result.get('error_code') if is_contract_v1 else None

        special_exit_codes = {
            1001: 2,  # 参数非法
            2003: 3,  # 未确认
            3001: 4,  # 命令不存在
            4002: 5,  # 超时
        }

        if error_code in special_exit_codes:
            return special_exit_codes[error_code]

        return 1

    def should_initialize_full_llm(self, query: str) -> bool:
        """快速路径决策逻辑：是否需要重型 LLM？"""
        query_lower = query.lower().strip()
        fast_keywords = ['--version', '-v', 'status', 'help', '/help', '/profiler_report']
        if any(k == query_lower for k in fast_keywords):
            return False
        return True

    def _sanitize_for_json(self, obj: Any) -> Any:
        """清理对象以确保 JSON 序列化安全"""
        if isinstance(obj, dict):
            return {k: self._sanitize_for_json(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._sanitize_for_json(item) for item in obj]
        elif isinstance(obj, (str, int, float, bool)) or obj is None:
            return obj
        else:
            return str(obj)

    @staticmethod
    def _get_error_description(error_code: int) -> str:
        """获取错误码描述"""
        error_descriptions = {
            1001: "参数非法",
            2003: "危险命令未确认",
            3001: "命令不存在",
            4001: "内部错误",
            4002: "执行超时",
        }
        return error_descriptions.get(error_code, "未知错误")
