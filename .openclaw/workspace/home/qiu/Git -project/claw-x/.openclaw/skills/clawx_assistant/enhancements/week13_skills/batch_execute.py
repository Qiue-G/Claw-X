"""---
name: batch_execute
version: "1.0.0"
description: 批量执行多个命令
author: ClawX Team
tags: ['batch', 'execute', 'parallel']
commands: ["batch_run"]
---"""

"""
Week 13 - Batch Execute
批量执行工具

功能:
- 批量执行多个命令
- 并行/串行执行
- 结果聚合
- 错误隔离
- 超时控制
- 重试机制

命令:
- /batch_run --commands "cmd1; cmd2; cmd3"
- /batch_run --file commands.txt
- /batch_run --parallel
- /batch_run --timeout 30
- /batch_run --continue-on-error
- /batch_run --retry 3
"""

import subprocess
import json
import time
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading


class BatchExecutor:
    """批量执行器"""
    
    def __init__(self):
        self.name = "batch_execute"
        self.version = "1.0.0"
        self.default_timeout = 60  # 默认超时 60 秒
        self.default_retry = 0     # 默认不重试
        self.lock = threading.Lock()
    
    # ========== 执行单个命令 ==========
    
    def execute_single(
        self,
        command: str,
        timeout: int = None,
        retry: int = 0
    ) -> Dict[str, Any]:
        """执行单个命令"""
        result = {
            "command": command,
            "status": "unknown",
            "output": "",
            "error": "",
            "execution_time": 0,
            "retries": 0
        }
        
        timeout = timeout or self.default_timeout
        start_time = time.time()
        
        # 重试逻辑
        attempts = retry + 1
        for attempt in range(attempts):
            try:
                proc_result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                
                result["execution_time"] = time.time() - start_time
                result["retries"] = attempt
                
                if proc_result.returncode == 0:
                    result["status"] = "success"
                    result["output"] = proc_result.stdout
                else:
                    result["status"] = "failed"
                    result["error"] = proc_result.stderr
                    
                    # 如果失败且还有重试机会，继续重试
                    if attempt < attempts - 1:
                        time.sleep(0.5)  # 等待 0.5 秒后重试
                        continue
                
                break  # 成功或无重试机会，退出循环
                
            except subprocess.TimeoutExpired:
                result["status"] = "timeout"
                result["error"] = f"命令执行超时（{timeout}秒）"
                result["execution_time"] = timeout
                break
                
            except Exception as e:
                result["status"] = "error"
                result["error"] = str(e)
                result["execution_time"] = time.time() - start_time
                
                if attempt < attempts - 1:
                    time.sleep(0.5)
                    continue
                break
        
        return result
    
    # ========== 串行执行 ==========
    
    def run_sequential(
        self,
        commands: List[str],
        timeout: int = None,
        retry: int = 0,
        continue_on_error: bool = False
    ) -> Dict[str, Any]:
        """串行执行命令"""
        results = {
            "mode": "sequential",
            "total": len(commands),
            "results": [],
            "summary": {
                "success": 0,
                "failed": 0,
                "timeout": 0
            },
            "aggregated_output": "",
            "total_time": 0
        }
        
        start_time = time.time()
        
        for i, cmd in enumerate(commands):
            result = self.execute_single(cmd, timeout, retry)
            results["results"].append(result)
            
            # 更新统计
            if result["status"] == "success":
                results["summary"]["success"] += 1
                results["aggregated_output"] += f"=== Command {i+1}: {cmd} ===\n"
                results["aggregated_output"] += result["output"] + "\n\n"
            else:
                results["summary"]["failed"] += 1
                if result["status"] == "timeout":
                    results["summary"]["timeout"] += 1
                
                if not continue_on_error:
                    results["aggregated_output"] += f"=== Command {i+1} failed: {cmd} ===\n"
                    results["aggregated_output"] += result["error"] + "\n\n"
                    break  # 停止执行
        
        results["total_time"] = time.time() - start_time
        return results
    
    # ========== 并行执行 ==========
    
    def run_parallel(
        self,
        commands: List[str],
        timeout: int = None,
        retry: int = 0,
        max_workers: int = 5
    ) -> Dict[str, Any]:
        """并行执行命令"""
        results = {
            "mode": "parallel",
            "total": len(commands),
            "results": [],
            "summary": {
                "success": 0,
                "failed": 0,
                "timeout": 0
            },
            "aggregated_output": "",
            "total_time": 0
        }
        
        start_time = time.time()
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交所有任务
            future_to_cmd = {
                executor.submit(
                    self.execute_single,
                    cmd,
                    timeout,
                    retry
                ): (i, cmd) for i, cmd in enumerate(commands)
            }
            
            # 收集结果
            results_list = [None] * len(commands)
            for future in as_completed(future_to_cmd):
                idx, cmd = future_to_cmd[future]
                result = future.result()
                result["index"] = idx
                results_list[idx] = result
                
                # 更新统计
                if result["status"] == "success":
                    results["summary"]["success"] += 1
                else:
                    results["summary"]["failed"] += 1
                    if result["status"] == "timeout":
                        results["summary"]["timeout"] += 1
            
            results["results"] = results_list
            
            # 聚合输出（按原始顺序）
            for i, result in enumerate(results_list):
                if result:
                    results["aggregated_output"] += f"=== Command {i+1}: {result['command']} ===\n"
                    if result["status"] == "success":
                        results["aggregated_output"] += result["output"] + "\n\n"
                    else:
                        results["aggregated_output"] += f"Error: {result['error']}\n\n"
        
        results["total_time"] = time.time() - start_time
        return results
    
    # ========== 从文件读取命令 ==========
    
    def run_from_file(
        self,
        file_path: str,
        parallel: bool = False,
        timeout: int = None,
        retry: int = 0,
        continue_on_error: bool = False
    ) -> Dict[str, Any]:
        """从文件读取命令并执行"""
        result = {
            "file": file_path,
            "exists": False,
            "commands_count": 0,
            "execution_result": None
        }
        
        # 检查文件是否存在
        import os
        if not os.path.exists(file_path):
            result["exists"] = False
            result["error"] = f"文件不存在：{file_path}"
            return result
        
        result["exists"] = True
        
        # 读取命令
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 过滤空行和注释
                commands = [
                    line.strip()
                    for line in lines
                    if line.strip() and not line.strip().startswith('#')
                ]
                result["commands_count"] = len(commands)
        except Exception as e:
            result["error"] = str(e)
            return result
        
        # 执行命令
        if parallel:
            exec_result = self.run_parallel(
                commands,
                timeout,
                retry
            )
        else:
            exec_result = self.run_sequential(
                commands,
                timeout,
                retry,
                continue_on_error
            )
        
        result["execution_result"] = exec_result
        return result


# ========== 命令处理器 ==========

def batch_run_command(args: Dict[str, Any]) -> str:
    """batch_run 命令处理器"""
    executor = BatchExecutor()
    
    # 从文件读取
    if args.get("file"):
        result = executor.run_from_file(
            args["file"],
            parallel=args.get("parallel", False),
            timeout=args.get("timeout"),
            retry=args.get("retry", 0),
            continue_on_error=args.get("continue-on-error", False)
        )
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # 从参数读取命令
    elif args.get("commands"):
        # 分割命令（支持分号分隔）
        commands_str = args["commands"]
        commands = [cmd.strip() for cmd in commands_str.split(";") if cmd.strip()]
        
        if not commands:
            return json.dumps({
                "error": "没有提供有效的命令"
            }, indent=2, ensure_ascii=False)
        
        # 执行
        if args.get("parallel"):
            result = executor.run_parallel(
                commands,
                timeout=args.get("timeout"),
                retry=args.get("retry", 0)
            )
        else:
            result = executor.run_sequential(
                commands,
                timeout=args.get("timeout"),
                retry=args.get("retry", 0),
                continue_on_error=args.get("continue-on-error", False)
            )
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    else:
        return json.dumps({
            "error": "请提供 --commands 或 --file 参数",
            "usage": """
/batch_run --commands "cmd1; cmd2; cmd3"
/batch_run --file commands.txt
/batch_run --commands "cmd1; cmd2" --parallel
/batch_run --commands "cmd1; cmd2" --timeout 30
/batch_run --commands "cmd1; cmd2" --retry 3
"""
        }, indent=2, ensure_ascii=False)


# ========== 导出 ==========

__all__ = ['BatchExecutor', 'batch_run_command']


if __name__ == "__main__":
    # 测试
    executor = BatchExecutor()
    
    print("=" * 60)
    print("Week 13 - Batch Execute 测试")
    print("=" * 60)
    
    print("\n1. 串行执行:")
    commands = ["echo 'Hello'", "pwd", "whoami"]
    result = executor.run_sequential(commands)
    print(f"模式：{result['mode']}")
    print(f"总数：{result['total']}")
    print(f"成功：{result['summary']['success']}")
    print(f"失败：{result['summary']['failed']}")
    print(f"总时间：{result['total_time']:.2f}s")
    
    print("\n2. 并行执行:")
    commands = ["sleep 1 && echo '1'", "sleep 1 && echo '2'", "sleep 1 && echo '3'"]
    result = executor.run_parallel(commands)
    print(f"模式：{result['mode']}")
    print(f"总数：{result['total']}")
    print(f"成功：{result['summary']['success']}")
    print(f"总时间：{result['total_time']:.2f}s (并行应该 < 3s)")
    
    print("\n3. 错误处理:")
    commands = ["echo 'OK'", "invalid_command", "echo 'Still OK'"]
    result = executor.run_sequential(commands, continue_on_error=True)
    print(f"成功：{result['summary']['success']}")
    print(f"失败：{result['summary']['failed']}")
    print("出错继续执行：✅")
