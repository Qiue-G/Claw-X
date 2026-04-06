#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ClawX AI Assistant - OpenClaw 标准 CLI 入口（Contract v1）

严格遵循 OpenClaw 宿主协议文档：
- 从 stdin 读取 JSON 请求（command/args/context）
- 直接调用 execute_contract() 执行
- 输出标准 Contract v1 JSON 响应

请求示例：
{
  "command": "bash_command_handler",
  "args": {"cmd": "echo hello"},
  "context": {
    "trace_id": "a7f5b9d4f1e54f25bff9b5b5d5e8b001",
    "confirmed": false
  }
}

响应示例：
{
  "success": true,
  "output": "hello",
  "error": null,
  "error_code": null,
  "data": {"raw": ...},
  "meta": {
    "trace_id": "a7f5b9d4f1e54f25bff9b5b5d5e8b001",
    "duration_ms": 12,
    "cached": false,
    "command": "bash_command_handler",
    "category": "READ_ONLY",
    "risk": "READ_ONLY",
    "cache_hit": false
  }
}
"""

import sys
import json
import os
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from core.command_aggregator import CommandAggregator
from core.config_injector import get_config_injector


def main():
    """
    OpenClaw 标准 CLI 入口
    
    从 stdin 读取 JSON 请求，调用 execute_contract()，输出标准 Contract v1 响应
    """
    try:
        # 从 stdin 读取 JSON 请求
        request_text = sys.stdin.read().strip()
        
        if not request_text:
            # 兼容模式：如果没有 stdin 输入，尝试从命令行参数读取
            if len(sys.argv) > 1:
                request_text = " ".join(sys.argv[1:])
            else:
                error_response = {
                    "success": False,
                    "output": "",
                    "error": "No input provided. Please provide JSON via stdin or command line arguments.",
                    "error_code": 1001,
                    "data": {"raw": None},
                    "meta": {
                        "trace_id": "error_no_input",
                        "duration_ms": 0,
                        "cached": False,
                        "command": "unknown",
                        "category": "INTERNAL",
                        "risk": "READ_ONLY"
                    }
                }
                print(json.dumps(error_response, ensure_ascii=False))
                sys.exit(2)
        
        # 解析 JSON 请求
        try:
            request = json.loads(request_text)
        except json.JSONDecodeError as e:
            # 如果不是 JSON，尝试将其视为简单查询字符串
            request = {
                "command": "chat",
                "args": {"query": request_text},
                "context": {}
            }
        
        # 验证请求结构
        if not isinstance(request, dict):
            error_response = {
                "success": False,
                "output": "",
                "error": "Invalid request format: expected JSON object",
                "error_code": 1001,
                "data": {"raw": None},
                "meta": {
                    "trace_id": "error_invalid_format",
                    "duration_ms": 0,
                    "cached": False,
                    "command": "unknown",
                    "category": "INTERNAL",
                    "risk": "READ_ONLY"
                }
            }
            print(json.dumps(error_response, ensure_ascii=False))
            sys.exit(2)
        
        # 提取请求字段
        command = request.get('command')
        args = request.get('args', {})
        context = request.get('context', {})
        
        # 验证 command 字段
        if not command or not isinstance(command, str):
            error_response = {
                "success": False,
                "output": "",
                "error": "Missing or invalid 'command' field (must be a non-empty string)",
                "error_code": 1001,
                "data": {"raw": None},
                "meta": {
                    "trace_id": context.get('trace_id', 'error_no_command'),
                    "duration_ms": 0,
                    "cached": False,
                    "command": "unknown",
                    "category": "INTERNAL",
                    "risk": "READ_ONLY"
                }
            }
            print(json.dumps(error_response, ensure_ascii=False))
            sys.exit(2)
        
        # 验证 args 字段
        if args is not None and not isinstance(args, dict):
            error_response = {
                "success": False,
                "output": "",
                "error": "Invalid 'args' field (must be an object or null)",
                "error_code": 1001,
                "data": {"raw": None},
                "meta": {
                    "trace_id": context.get('trace_id', 'error_invalid_args'),
                    "duration_ms": 0,
                    "cached": False,
                    "command": command,
                    "category": "INTERNAL",
                    "risk": "READ_ONLY"
                }
            }
            print(json.dumps(error_response, ensure_ascii=False))
            sys.exit(2)
        
        # 验证 context 字段
        if context is not None and not isinstance(context, dict):
            error_response = {
                "success": False,
                "output": "",
                "error": "Invalid 'context' field (must be an object or null)",
                "error_code": 1001,
                "data": {"raw": None},
                "meta": {
                    "trace_id": 'error_invalid_context',
                    "duration_ms": 0,
                    "cached": False,
                    "command": command,
                    "category": "INTERNAL",
                    "risk": "READ_ONLY"
                }
            }
            print(json.dumps(error_response, ensure_ascii=False))
            sys.exit(2)
        
        # 初始化配置注入器（Week 22 Day 4）
        # 从环境变量/本地文件加载宿主注入的配置
        injector = get_config_injector()
        config = injector.get_config()
        
        # 将配置传递给命令聚合器（用于缓存、权限等）
        # 注意：配置已在全局单例中，命令聚合器会自动获取
        
        # 初始化 ClawXAssistant 以注册所有命令
        # 注意：命令是在 ClawXAssistant.__init__() 中通过 patch 注册的
        from clawx_integration import ClawXAssistant
        from core.bridge import ExecutionMode
        
        print("🚀 Initializing ClawX Assistant...", file=sys.stderr)
        print(f"📦 Config loaded: cache.enabled={config.get('cache', {}).get('enabled', True)}", file=sys.stderr)
        
        assistant = ClawXAssistant(mode=ExecutionMode.ONESHOT)
        aggregator = assistant.command_system
        
        # 执行命令
        result = aggregator.execute_contract(
            name=command,
            args=args,
            context=context
        )
        
        # 输出标准 JSON 响应
        print(json.dumps(result, ensure_ascii=False))
        
        # 根据 success 设置退出码
        sys.exit(0 if result.get('success', False) else 1)
        
    except Exception as e:
        # 未预期的异常
        error_response = {
            "success": False,
            "output": "",
            "error": f"Internal error: {str(e)}",
            "error_code": 4001,
            "data": {"raw": None},
            "meta": {
                "trace_id": "error_exception",
                "duration_ms": 0,
                "cached": False,
                "command": "unknown",
                "category": "INTERNAL",
                "risk": "READ_ONLY"
            }
        }
        print(json.dumps(error_response, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
