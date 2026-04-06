"""---
name: debug_enhanced
version: "1.0.0"
description: 系统诊断工具（集成 ps/top/env）
author: ClawX Team
tags: ['debug', 'system', 'diagnosis']
commands: ["debug_enhanced"]
---"""

"""
Week 13 - Debug Enhanced
调试辅助工具（集成 ps/top/env 命令）

功能:
- 系统状态诊断（ps/top/env）
- 进程分析
- 内存使用分析
- 磁盘空间分析
- 错误分析
- 日志分析
- 自动诊断

命令:
- /debug_enhanced --system
- /debug_enhanced --process
- /debug_enhanced --memory
- /debug_enhanced --disk
- /debug_enhanced --error <msg>
- /debug_enhanced --auto
"""

import subprocess
import os
import json
from typing import Dict, List, Optional, Any


class DebugEnhanced:
    """调试增强工具"""
    
    def __init__(self):
        self.name = "debug_enhanced"
        self.version = "1.0.0"
    
    # ========== 系统诊断 ==========
    
    def system_diagnosis(self) -> Dict[str, Any]:
        """系统状态诊断（ps/top/env）"""
        result = {
            "system": {},
            "processes": [],
            "issues": [],
            "suggestions": []
        }
        
        # CPU 和内存
        try:
            cpu_result = subprocess.run(
                ["top", "-bn1"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if cpu_result.returncode == 0:
                lines = cpu_result.stdout.split("\n")
                # 解析 CPU 使用率
                for line in lines[:5]:
                    if "Cpu(s)" in line:
                        cpu_parts = line.split(",")
                        cpu_usage = cpu_parts[0].split(":")[1].strip().split()[0]
                        result["system"]["cpu"] = f"{cpu_usage}%"
                        if float(cpu_usage) > 80:
                            result["issues"].append("高 CPU 使用率")
                            result["suggestions"].append("检查高 CPU 进程")
                    
                    if "MiB Mem" in line:
                        mem_parts = line.split()
                        total = mem_parts[3]
                        used = mem_parts[5]
                        result["system"]["memory"] = f"{used}/{total} MiB"
                        # 计算使用率
                        try:
                            used_val = float(used.replace(",", ""))
                            total_val = float(total.replace(",", ""))
                            mem_usage = (used_val / total_val) * 100
                            if mem_usage > 80:
                                result["issues"].append("高内存使用率")
                                result["suggestions"].append("检查内存泄漏")
                        except:
                            pass
        except Exception as e:
            result["system"]["cpu"] = "N/A"
            result["system"]["memory"] = "N/A"
        
        # 磁盘空间
        try:
            disk_result = subprocess.run(
                ["df", "-h", "/"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if disk_result.returncode == 0:
                lines = disk_result.stdout.split("\n")
                if len(lines) >= 2:
                    parts = lines[1].split()
                    result["system"]["disk"] = {
                        "total": parts[1],
                        "used": parts[2],
                        "available": parts[3],
                        "usage": parts[4]
                    }
                    usage_percent = int(parts[4].replace("%", ""))
                    if usage_percent > 80:
                        result["issues"].append("磁盘空间不足")
                        result["suggestions"].append("清理磁盘空间")
        except Exception as e:
            result["system"]["disk"] = "N/A"
        
        # 进程列表
        try:
            ps_result = subprocess.run(
                ["ps", "aux", "--sort=-%cpu"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if ps_result.returncode == 0:
                lines = ps_result.stdout.split("\n")[1:6]  # 前 5 个进程
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 11:
                        result["processes"].append({
                            "user": parts[0],
                            "cpu": parts[2],
                            "memory": parts[3],
                            "command": " ".join(parts[10:])
                        })
        except Exception as e:
            pass
        
        return result
    
    # ========== 进程分析 ==========
    
    def process_analysis(self) -> Dict[str, Any]:
        """进程分析"""
        result = {
            "total_processes": 0,
            "top_cpu": [],
            "top_memory": [],
            "zombie_processes": []
        }
        
        try:
            ps_result = subprocess.run(
                ["ps", "aux", "--sort=-%cpu"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if ps_result.returncode == 0:
                lines = ps_result.stdout.split("\n")[1:]
                result["total_processes"] = len([l for l in lines if l.strip()])
                
                # Top CPU
                for line in lines[:5]:
                    parts = line.split()
                    if len(parts) >= 11:
                        result["top_cpu"].append({
                            "pid": parts[1],
                            "cpu": parts[2],
                            "command": " ".join(parts[10:])
                        })
                
                # Top Memory (按内存排序)
                ps_mem = subprocess.run(
                    ["ps", "aux", "--sort=-%mem"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if ps_mem.returncode == 0:
                    mem_lines = ps_mem.stdout.split("\n")[1:6]
                    for line in mem_lines:
                        parts = line.split()
                        if len(parts) >= 11:
                            result["top_memory"].append({
                                "pid": parts[1],
                                "memory": parts[3],
                                "command": " ".join(parts[10:])
                            })
                
                # Zombie 进程
                for line in lines:
                    if " Z " in line:
                        parts = line.split()
                        result["zombie_processes"].append({
                            "pid": parts[1],
                            "command": " ".join(parts[10:])
                        })
        except Exception as e:
            pass
        
        return result
    
    # ========== 内存分析 ==========
    
    def memory_analysis(self) -> Dict[str, Any]:
        """内存使用分析"""
        result = {
            "total": "N/A",
            "used": "N/A",
            "free": "N/A",
            "available": "N/A",
            "usage_percent": "N/A",
            "top_processes": []
        }
        
        try:
            # 使用 free 命令
            free_result = subprocess.run(
                ["free", "-m"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if free_result.returncode == 0:
                lines = free_result.stdout.split("\n")
                mem_line = lines[1]
                parts = mem_line.split()
                result["total"] = f"{parts[1]} MB"
                result["used"] = f"{parts[2]} MB"
                result["free"] = f"{parts[3]} MB"
                result["available"] = f"{parts[6]} MB"
                
                total = int(parts[1])
                used = int(parts[2])
                result["usage_percent"] = f"{(used / total) * 100:.1f}%"
        except Exception as e:
            pass
        
        # Top 内存进程
        try:
            ps_result = subprocess.run(
                ["ps", "aux", "--sort=-%mem"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if ps_result.returncode == 0:
                lines = ps_result.stdout.split("\n")[1:6]
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 11:
                        result["top_processes"].append({
                            "pid": parts[1],
                            "memory": parts[3],
                            "command": " ".join(parts[10:])
                        })
        except Exception as e:
            pass
        
        return result
    
    # ========== 磁盘分析 ==========
    
    def disk_analysis(self) -> Dict[str, Any]:
        """磁盘空间分析"""
        result = {
            "filesystems": [],
            "high_usage": [],
            "suggestions": []
        }
        
        try:
            df_result = subprocess.run(
                ["df", "-h"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if df_result.returncode == 0:
                lines = df_result.stdout.split("\n")[1:]
                for line in lines:
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 6:
                            fs_info = {
                                "filesystem": parts[0],
                                "size": parts[1],
                                "used": parts[2],
                                "available": parts[3],
                                "usage": parts[4],
                                "mounted_on": parts[5]
                            }
                            result["filesystems"].append(fs_info)
                            
                            # 检查高使用率
                            try:
                                usage = int(parts[4].replace("%", ""))
                                if usage > 80:
                                    result["high_usage"].append(fs_info)
                                    result["suggestions"].append(
                                        f"清理 {parts[5]} 上的空间（使用率 {usage}%）"
                                    )
                            except:
                                pass
        except Exception as e:
            pass
        
        return result
    
    # ========== 错误分析 ==========
    
    def error_analysis(self, error_msg: str) -> Dict[str, Any]:
        """错误分析"""
        result = {
            "error_type": "unknown",
            "description": "",
            "common_causes": [],
            "suggestions": []
        }
        
        error_lower = error_msg.lower()
        
        # 常见错误模式匹配
        if "permission denied" in error_lower:
            result["error_type"] = "permission_error"
            result["description"] = "权限错误：没有执行操作的权限"
            result["common_causes"] = [
                "文件/目录权限不足",
                "需要 root 权限",
                "SELinux/AppArmor 限制"
            ]
            result["suggestions"] = [
                "使用 sudo 提升权限",
                "检查文件权限：ls -la",
                "修改权限：chmod +x"
            ]
        
        elif "no such file" in error_lower or "not found" in error_lower:
            result["error_type"] = "file_not_found"
            result["description"] = "文件未找到"
            result["common_causes"] = [
                "文件路径错误",
                "文件已被删除",
                "相对路径问题"
            ]
            result["suggestions"] = [
                "检查文件路径是否正确",
                "使用绝对路径",
                "确认文件存在：ls -la <path>"
            ]
        
        elif "connection" in error_lower or "network" in error_lower:
            result["error_type"] = "network_error"
            result["description"] = "网络连接错误"
            result["common_causes"] = [
                "网络不通",
                "目标服务未启动",
                "防火墙阻止"
            ]
            result["suggestions"] = [
                "检查网络连接：ping",
                "检查服务状态：systemctl status",
                "检查防火墙：ufw status"
            ]
        
        elif "memory" in error_lower or "out of memory" in error_lower:
            result["error_type"] = "memory_error"
            result["description"] = "内存错误"
            result["common_causes"] = [
                "内存不足",
                "内存泄漏",
                "进程占用过多内存"
            ]
            result["suggestions"] = [
                "检查内存使用：free -h",
                "查找内存泄漏进程",
                "增加 swap 空间"
            ]
        
        elif "disk" in error_lower or "no space" in error_lower:
            result["error_type"] = "disk_error"
            result["description"] = "磁盘空间错误"
            result["common_causes"] = [
                "磁盘空间不足",
                "inode 耗尽",
                "大文件占用空间"
            ]
            result["suggestions"] = [
                "检查磁盘空间：df -h",
                "查找大文件：du -sh *",
                "清理日志和临时文件"
            ]
        
        elif "timeout" in error_lower:
            result["error_type"] = "timeout_error"
            result["description"] = "超时错误"
            result["common_causes"] = [
                "网络延迟",
                "服务响应慢",
                "超时时间设置过短"
            ]
            result["suggestions"] = [
                "增加超时时间",
                "检查服务状态",
                "检查网络连接"
            ]
        
        else:
            result["description"] = "未识别的错误类型"
            result["suggestions"] = [
                "查看完整错误日志",
                "搜索错误信息",
                "检查系统日志：dmesg, journalctl"
            ]
        
        return result
    
    # ========== 日志分析 ==========
    
    def log_analysis(self, log_file: str) -> Dict[str, Any]:
        """日志分析"""
        result = {
            "file": log_file,
            "exists": False,
            "lines": 0,
            "errors": 0,
            "warnings": 0,
            "recent_errors": []
        }
        
        # 检查文件是否存在
        if not os.path.exists(log_file):
            result["exists"] = False
            result["suggestions"] = ["检查日志文件路径是否正确"]
            return result
        
        result["exists"] = True
        
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                result["lines"] = len(lines)
                
                # 统计错误和警告
                for line in lines[-1000:]:  # 只看最后 1000 行
                    line_lower = line.lower()
                    if "error" in line_lower or "exception" in line_lower:
                        result["errors"] += 1
                        if len(result["recent_errors"]) < 5:
                            result["recent_errors"].append(line.strip()[:200])
                    elif "warning" in line_lower or "warn" in line_lower:
                        result["warnings"] += 1
        except Exception as e:
            result["error"] = str(e)
        
        return result
    
    # ========== 自动诊断 ==========
    
    def auto_diagnosis(self) -> Dict[str, Any]:
        """自动诊断"""
        result = {
            "timestamp": "",
            "system_status": "unknown",
            "issues": [],
            "suggestions": [],
            "details": {}
        }
        
        import datetime
        result["timestamp"] = datetime.datetime.now().isoformat()
        
        # 系统诊断
        system_diag = self.system_diagnosis()
        result["details"]["system"] = system_diag
        
        # 收集所有问题
        all_issues = system_diag.get("issues", [])
        all_suggestions = system_diag.get("suggestions", [])
        
        # 检查 zombie 进程
        process_diag = self.process_analysis()
        if process_diag.get("zombie_processes"):
            all_issues.append(f"发现 {len(process_diag['zombie_processes'])} 个僵尸进程")
            all_suggestions.append("清理僵尸进程：kill -9 <pid>")
        
        # 检查内存使用
        memory_diag = self.memory_analysis()
        try:
            if memory_diag.get("usage_percent", "0%").replace("%", ""):
                usage = float(memory_diag["usage_percent"].replace("%", ""))
                if usage > 90:
                    all_issues.append(f"内存使用率过高：{usage}%")
                    all_suggestions.append("立即检查内存占用进程")
        except:
            pass
        
        # 检查磁盘
        disk_diag = self.disk_analysis()
        if disk_diag.get("high_usage"):
            for fs in disk_diag["high_usage"]:
                all_issues.append(f"磁盘 {fs['mounted_on']} 使用率：{fs['usage']}")
        
        # 汇总
        result["issues"] = all_issues
        result["suggestions"] = all_suggestions
        
        # 系统状态评估
        if len(all_issues) == 0:
            result["system_status"] = "healthy"
        elif len(all_issues) <= 2:
            result["system_status"] = "warning"
        else:
            result["system_status"] = "critical"
        
        return result


# ========== 命令处理器 ==========

def debug_enhanced_command(args: Dict[str, Any]) -> str:
    """debug_enhanced 命令处理器"""
    debugger = DebugEnhanced()
    
    # --system: 系统诊断
    if args.get("system"):
        result = debugger.system_diagnosis()
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --process: 进程分析
    elif args.get("process"):
        result = debugger.process_analysis()
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --memory: 内存分析
    elif args.get("memory"):
        result = debugger.memory_analysis()
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --disk: 磁盘分析
    elif args.get("disk"):
        result = debugger.disk_analysis()
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --error <msg>: 错误分析
    elif args.get("error"):
        result = debugger.error_analysis(args["error"])
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --log <file>: 日志分析
    elif args.get("log"):
        result = debugger.log_analysis(args["log"])
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --auto: 自动诊断（默认）
    else:
        result = debugger.auto_diagnosis()
        return json.dumps(result, indent=2, ensure_ascii=False)


# ========== 导出 ==========

__all__ = ['DebugEnhanced', 'debug_enhanced_command']


if __name__ == "__main__":
    # 测试
    debugger = DebugEnhanced()
    
    print("=" * 60)
    print("Week 13 - Debug Enhanced 测试")
    print("=" * 60)
    
    print("\n1. 系统诊断:")
    result = debugger.system_diagnosis()
    print(json.dumps(result, indent=2, ensure_ascii=False)[:1000])
    
    print("\n2. 自动诊断:")
    result = debugger.auto_diagnosis()
    print(json.dumps(result, indent=2, ensure_ascii=False)[:1000])
    
    print("\n3. 错误分析:")
    result = debugger.error_analysis("Permission denied")
    print(json.dumps(result, indent=2, ensure_ascii=False))
