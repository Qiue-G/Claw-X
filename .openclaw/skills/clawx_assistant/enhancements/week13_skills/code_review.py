"""---
name: code_review
version: "1.0.0"
description: 代码审查工具（质量 + 安全 + 风格 + 性能）
author: ClawX Team
tags: ['code', 'review', 'quality', 'security']
commands: ["code_review"]
---"""

"""
Week 13 - Code Review
代码审查工具

功能:
- 代码质量检查
- 安全检查
- 代码风格检查
- 性能分析
- 生成详细报告

命令:
- /code_review --file <path>
- /code_review --quality
- /code_review --security
- /code_review --all
"""

import os
import re
import json
from typing import Dict, List, Any, Optional


class CodeReviewer:
    """代码审查器"""
    
    def __init__(self):
        self.name = "code_review"
        self.version = "1.0.0"
        self.issues = []
    
    # ========== 代码质量检查 ==========
    
    def review_quality(self, code: str, language: str = "python") -> Dict[str, Any]:
        """代码质量检查"""
        result = {
            "type": "quality",
            "score": 100,
            "issues": [],
            "suggestions": []
        }
        
        lines = code.split("\n")
        
        # 检查函数长度
        function_pattern = r"^(def|function)\s+\w+"
        current_function = None
        function_start = 0
        function_lines = 0
        
        for i, line in enumerate(lines):
            if re.match(function_pattern, line.strip()):
                if current_function and function_lines > 50:
                    result["issues"].append({
                        "line": function_start,
                        "type": "quality",
                        "severity": "warning",
                        "message": f"函数 {current_function} 过长 ({function_lines} 行)，建议拆分为多个小函数"
                    })
                    result["score"] -= 5
                current_function = line.strip()
                function_start = i
                function_lines = 0
            else:
                function_lines += 1
        
        # 检查最后一个函数
        if current_function and function_lines > 50:
            result["issues"].append({
                "line": function_start,
                "type": "quality",
                "severity": "warning",
                "message": f"函数 {current_function} 过长 ({function_lines} 行)"
            })
            result["score"] -= 5
        
        # 检查嵌套深度
        max_depth = 0
        for i, line in enumerate(lines):
            stripped = line.lstrip()
            if stripped:
                indent = len(line) - len(stripped)
                depth = indent // 4
                if depth > max_depth:
                    max_depth = depth
                if depth > 5:
                    result["issues"].append({
                        "line": i,
                        "type": "quality",
                        "severity": "warning",
                        "message": f"嵌套过深 (深度 {depth})，建议重构"
                    })
                    result["score"] -= 3
        
        if max_depth > 4:
            result["suggestions"].append("考虑减少嵌套层级，使用提前返回或提取函数")
        
        # 检查注释率
        comment_lines = sum(1 for line in lines if line.strip().startswith("#") or line.strip().startswith("//"))
        total_lines = len([l for l in lines if l.strip()])
        if total_lines > 0:
            comment_ratio = comment_lines / total_lines
            if comment_ratio < 0.1:
                result["issues"].append({
                    "type": "quality",
                    "severity": "info",
                    "message": f"注释率过低 ({comment_ratio:.1%})，建议增加注释"
                })
                result["score"] -= 5
        
        # 检查重复代码（简单版本）
        line_counts = {}
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                line_counts[stripped] = line_counts.get(stripped, 0) + 1
        
        duplicates = sum(1 for count in line_counts.values() if count > 3)
        if duplicates > 5:
            result["issues"].append({
                "type": "quality",
                "severity": "warning",
                "message": f"发现 {duplicates} 处重复代码，建议提取为函数"
            })
            result["score"] -= 5
        
        result["score"] = max(0, result["score"])
        return result
    
    # ========== 安全检查 ==========
    
    def review_security(self, code: str, language: str = "python") -> Dict[str, Any]:
        """安全检查"""
        result = {
            "type": "security",
            "score": 100,
            "issues": [],
            "critical": 0,
            "warning": 0
        }
        
        # 常见安全漏洞模式
        security_patterns = [
            # SQL 注入
            (r"execute\s*\(\s*['\"]SELECT.*%s", "critical", "可能的 SQL 注入风险，使用参数化查询"),
            (r"cursor\.execute\s*\([^,]+%", "critical", "可能的 SQL 注入风险，使用参数化查询"),
            
            # 命令注入
            (r"os\.system\s*\(", "critical", "命令注入风险，使用 subprocess 替代"),
            (r"subprocess\.call\s*\([^,]+shell\s*=\s*True", "warning", "避免使用 shell=True"),
            
            # 硬编码密码/密钥
            (r"password\s*=\s*['\"][^'\"]+['\"]", "critical", "硬编码密码，建议使用环境变量"),
            (r"secret\s*=\s*['\"][^'\"]+['\"]", "critical", "硬编码密钥，建议使用环境变量"),
            (r"api_key\s*=\s*['\"][^'\"]+['\"]", "critical", "硬编码 API 密钥，建议使用环境变量"),
            
            # 不安全的随机数
            (r"import\s+random\s*$", "info", "random 模块不适合加密用途，使用 secrets 模块"),
            
            # 不安全的反序列化
            (r"pickle\.loads?\s*\(", "critical", "不安全的反序列化，避免使用 pickle 加载不可信数据"),
            (r"yaml\.load\s*\([^)]*\)", "critical", "不安全的 YAML 加载，使用 yaml.safe_load"),
            
            # 路径遍历
            (r"open\s*\([^,]*\+.*\)", "warning", "可能的路径遍历风险，验证文件路径"),
            
            # 调试代码
            (r"print\s*\([^)]*password", "warning", "打印敏感信息"),
            (r"logging\.debug\s*\([^)]*password", "warning", "日志记录敏感信息"),
        ]
        
        for pattern, severity, message in security_patterns:
            matches = re.finditer(pattern, code, re.MULTILINE)
            for match in matches:
                line_num = code[:match.start()].count("\n") + 1
                issue = {
                    "line": line_num,
                    "type": "security",
                    "severity": severity,
                    "message": message,
                    "code": match.group(0)[:50]
                }
                result["issues"].append(issue)
                
                if severity == "critical":
                    result["critical"] += 1
                    result["score"] -= 15
                elif severity == "warning":
                    result["warning"] += 1
                    result["score"] -= 5
                else:
                    result["score"] -= 2
        
        result["score"] = max(0, result["score"])
        return result
    
    # ========== 代码风格检查 ==========
    
    def review_style(self, code: str, language: str = "python") -> Dict[str, Any]:
        """代码风格检查"""
        result = {
            "type": "style",
            "score": 100,
            "issues": []
        }
        
        lines = code.split("\n")
        
        # 检查行长度
        for i, line in enumerate(lines):
            if len(line) > 120:
                result["issues"].append({
                    "line": i + 1,
                    "type": "style",
                    "severity": "info",
                    "message": f"行过长 ({len(line)} 字符)，建议不超过 120 字符"
                })
                result["score"] -= 1
        
        # 检查末尾空白
        for i, line in enumerate(lines):
            if line.endswith(" ") or line.endswith("\t"):
                result["issues"].append({
                    "line": i + 1,
                    "type": "style",
                    "severity": "info",
                    "message": "行末有多余空白"
                })
                result["score"] -= 1
        
        # 检查导入顺序（Python）
        if language == "python":
            import_lines = [i for i, line in enumerate(lines) if line.startswith("import ") or line.startswith("from ")]
            if len(import_lines) > 1:
                # 检查是否有空行分隔
                for i in range(len(import_lines) - 1):
                    if import_lines[i + 1] - import_lines[i] == 1:
                        # 连续导入，检查是否按字母顺序
                        pass  # 简化版本，不强制排序
        
        # 检查函数命名（Python snake_case）
        if language == "python":
            function_pattern = r"^def\s+(\w+)"
            for i, line in enumerate(lines):
                match = re.match(function_pattern, line)
                if match:
                    func_name = match.group(1)
                    if func_name != func_name.lower().replace("-", "_"):
                        if not func_name[0].isupper():  # 排除驼峰
                            result["issues"].append({
                                "line": i + 1,
                                "type": "style",
                                "severity": "info",
                                "message": f"函数名 {func_name} 建议使用 snake_case 风格"
                            })
                            result["score"] -= 1
        
        result["score"] = max(0, result["score"])
        return result
    
    # ========== 性能分析 ==========
    
    def review_performance(self, code: str, language: str = "python") -> Dict[str, Any]:
        """性能分析"""
        result = {
            "type": "performance",
            "score": 100,
            "issues": [],
            "suggestions": []
        }
        
        # 常见性能问题
        perf_patterns = [
            # 列表推导 vs 生成器
            (r"\[.*for.*in.*\]", "info", "考虑使用生成器表达式 (...) 节省内存"),
            
            # 字符串拼接
            (r"\+.*\+.*\+", "warning", "大量字符串拼接，建议使用 join()"),
            
            # 循环中的属性查找
            (r"for.*:\s*\n\s+.*\..*\..*", "info", "循环中多次属性查找，建议缓存到局部变量"),
            
            # 全局变量
            (r"global\s+\w+", "warning", "使用全局变量可能影响性能"),
        ]
        
        for pattern, severity, message in perf_patterns:
            if re.search(pattern, code, re.MULTILINE | re.DOTALL):
                result["issues"].append({
                    "type": "performance",
                    "severity": severity,
                    "message": message
                })
                if severity == "warning":
                    result["score"] -= 5
                else:
                    result["score"] -= 2
        
        result["score"] = max(0, result["score"])
        return result
    
    # ========== 生成报告 ==========
    
    def generate_report(self, code: str, language: str = "python", checks: List[str] = None) -> Dict[str, Any]:
        """生成完整审查报告"""
        if checks is None:
            checks = ["quality", "security", "style", "performance"]
        
        report = {
            "language": language,
            "lines_of_code": len(code.split("\n")),
            "checks_performed": checks,
            "overall_score": 100,
            "summary": {
                "critical": 0,
                "warning": 0,
                "info": 0
            },
            "results": {}
        }
        
        total_score = 0
        score_count = 0
        
        # 执行各项检查
        if "quality" in checks:
            quality_result = self.review_quality(code, language)
            report["results"]["quality"] = quality_result
            total_score += quality_result["score"]
            score_count += 1
            
            for issue in quality_result["issues"]:
                report["summary"][issue["severity"]] += 1
        
        if "security" in checks:
            security_result = self.review_security(code, language)
            report["results"]["security"] = security_result
            total_score += security_result["score"]
            score_count += 1
            
            for issue in security_result["issues"]:
                report["summary"][issue["severity"]] += 1
        
        if "style" in checks:
            style_result = self.review_style(code, language)
            report["results"]["style"] = style_result
            total_score += style_result["score"]
            score_count += 1
            
            for issue in style_result["issues"]:
                report["summary"]["info"] += 1
        
        if "performance" in checks:
            perf_result = self.review_performance(code, language)
            report["results"]["performance"] = perf_result
            total_score += perf_result["score"]
            score_count += 1
            
            for issue in perf_result["issues"]:
                report["summary"]["info"] += 1
        
        # 计算总体评分
        if score_count > 0:
            report["overall_score"] = round(total_score / score_count)
        
        return report


# ========== 命令处理器 ==========

def code_review_command(args: Dict[str, Any]) -> str:
    """code_review 命令处理器"""
    reviewer = CodeReviewer()
    
    # 从文件读取代码
    if args.get("file"):
        file_path = args["file"]
        if not os.path.exists(file_path):
            return json.dumps({
                "error": f"文件不存在：{file_path}"
            }, indent=2, ensure_ascii=False)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
        except Exception as e:
            return json.dumps({
                "error": f"读取文件失败：{e}"
            }, indent=2, ensure_ascii=False)
        
        # 检测语言
        language = "python"
        if file_path.endswith(".js"):
            language = "javascript"
        elif file_path.endswith(".java"):
            language = "java"
        
        # 确定检查项
        checks = []
        if args.get("quality"):
            checks.append("quality")
        if args.get("security"):
            checks.append("security")
        if args.get("style"):
            checks.append("style")
        if args.get("performance"):
            checks.append("performance")
        
        if not checks:
            checks = ["quality", "security", "style", "performance"]
        
        # 生成报告
        report = reviewer.generate_report(code, language, checks)
        report["file"] = file_path
        
        return json.dumps(report, indent=2, ensure_ascii=False)
    
    # 从 stdin 或参数读取代码（简化版本）
    elif args.get("code"):
        code = args["code"]
        checks = args.get("checks", ["quality", "security", "style", "performance"])
        report = reviewer.generate_report(code, "python", checks)
        return json.dumps(report, indent=2, ensure_ascii=False)
    
    else:
        return json.dumps({
            "error": "请提供 --file 或 --code 参数",
            "usage": """
/code_review --file <path>           # 审查文件
/code_review --file <path> --quality # 仅质量检查
/code_review --file <path> --security # 仅安全检查
/code_review --file <path> --all     # 全部检查
"""
        }, indent=2, ensure_ascii=False)


# ========== 导出 ==========

__all__ = ['CodeReviewer', 'code_review_command']


if __name__ == "__main__":
    # 测试
    reviewer = CodeReviewer()
    
    print("=" * 60)
    print("Week 13 - Code Review 测试")
    print("=" * 60)
    
    # 测试代码
    test_code = """
def example_function():
    password = "secret123"
    import random
    x = random.randint(1, 10)
    
    result = ""
    for i in range(100):
        result = result + str(i) + ","
    
    os.system("echo " + str(x))
    
    return result
"""
    
    print("\n测试代码审查:")
    report = reviewer.generate_report(test_code)
    print(f"总体评分：{report['overall_score']}/100")
    print(f"严重问题：{report['summary']['critical']}")
    print(f"警告：{report['summary']['warning']}")
    print(f"提示：{report['summary']['info']}")
    
    print("\n详细问题:")
    for check_type, result in report["results"].items():
        if result["issues"]:
            print(f"\n{check_type.upper()}:")
            for issue in result["issues"]:
                print(f"  - [{issue['severity']}] {issue['message']}")
