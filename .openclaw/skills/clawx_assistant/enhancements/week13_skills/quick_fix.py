"""---
name: quick_fix
version: "1.0.0"
description: 快速修复常见错误
author: ClawX Team
tags: ['fix', 'error', 'repair']
commands: ["quick_fix"]
---"""

"""
Week 13 - Quick Fix
快速修复常见错误

功能:
- 识别常见错误
- 生成修复建议
- 自动修复（部分错误）
- 错误库（10+ 常见错误）

命令:
- /quick_fix --error <msg>
- /quick_fix --file <path>
- /quick_fix --auto
"""

import os
import re
import json
from typing import Dict, List, Any, Optional


class QuickFixer:
    """快速修复器"""
    
    def __init__(self):
        self.name = "quick_fix"
        self.version = "1.0.0"
        self.error_patterns = self._init_error_patterns()
    
    def _init_error_patterns(self) -> Dict[str, Dict[str, Any]]:
        """初始化错误模式库"""
        return {
            # ========== Python 错误 ==========
            "syntax_error": {
                "pattern": r"SyntaxError:\s*(?:invalid syntax|unexpected EOF|missing parentheses)",
                "description": "语法错误",
                "common_causes": [
                    "缺少冒号",
                    "括号不匹配",
                    "缩进错误",
                    "拼写错误"
                ],
                "fixes": [
                    "检查行末是否缺少冒号（if/for/while/def/class 后）",
                    "检查括号是否成对出现",
                    "检查缩进是否一致（使用 4 个空格）",
                    "检查关键字拼写"
                ],
                "auto_fix": False
            },
            
            "indentation_error": {
                "pattern": r"IndentationError:\s*(?:expected an indented block|unexpected indent|unindent does not match)",
                "description": "缩进错误",
                "common_causes": [
                    "混合使用 tab 和空格",
                    "缩进层级不正确",
                    "缺少必要的缩进"
                ],
                "fixes": [
                    "统一使用空格（推荐 4 个空格）",
                    "检查代码块是否正确缩进",
                    "使用编辑器自动格式化"
                ],
                "auto_fix": False
            },
            
            "name_error": {
                "pattern": r"NameError:\s*name\s+'(\w+)'\s+is\s+not\s+defined",
                "description": "变量未定义",
                "common_causes": [
                    "变量名拼写错误",
                    "变量在使用前未定义",
                    "作用域问题"
                ],
                "fixes": [
                    "检查变量名拼写",
                    "确保变量在使用前已定义",
                    "检查变量作用域"
                ],
                "auto_fix": False
            },
            
            "type_error": {
                "pattern": r"TypeError:\s*(?:unsupported operand type|cannot concatenate|must be)",
                "description": "类型错误",
                "common_causes": [
                    "不同类型间进行运算",
                    "函数参数类型不匹配",
                    "字符串与数字拼接"
                ],
                "fixes": [
                    "使用类型转换（int(), str(), float()）",
                    "检查函数参数类型",
                    "使用 f-string 格式化字符串"
                ],
                "auto_fix": False
            },
            
            "attribute_error": {
                "pattern": r"AttributeError:\s*'(\w+)' object has no attribute '(\w+)'",
                "description": "属性错误",
                "common_causes": [
                    "对象没有该属性",
                    "属性名拼写错误",
                    "对象为 None"
                ],
                "fixes": [
                    "检查属性名拼写",
                    "使用 hasattr() 检查属性是否存在",
                    "检查对象是否为 None"
                ],
                "auto_fix": False
            },
            
            "import_error": {
                "pattern": r"(?:ImportError|ModuleNotFoundError):\s*(?:cannot import name|No module named)",
                "description": "导入错误",
                "common_causes": [
                    "模块未安装",
                    "模块名拼写错误",
                    "循环导入"
                ],
                "fixes": [
                    "使用 pip 安装缺失的模块",
                    "检查模块名拼写",
                    "重构代码避免循环导入"
                ],
                "auto_fix": False
            },
            
            "file_not_found": {
                "pattern": r"FileNotFoundError:\s*\[Errno 2\]",
                "description": "文件未找到",
                "common_causes": [
                    "文件路径错误",
                    "文件不存在",
                    "相对路径问题"
                ],
                "fixes": [
                    "检查文件路径是否正确",
                    "使用绝对路径",
                    "使用 os.path.exists() 检查文件是否存在"
                ],
                "auto_fix": False
            },
            
            "permission_error": {
                "pattern": r"PermissionError:\s*\[Errno 13\]",
                "description": "权限错误",
                "common_causes": [
                    "没有文件读写权限",
                    "需要 root 权限",
                    "文件被其他进程占用"
                ],
                "fixes": [
                    "使用 sudo 提升权限",
                    "检查文件权限：ls -la",
                    "关闭占用文件的程序"
                ],
                "auto_fix": False
            },
            
            "key_error": {
                "pattern": r"KeyError:\s*'(\w+)'",
                "description": "键错误",
                "common_causes": [
                    "字典中不存在该键",
                    "键名拼写错误",
                    "键类型错误"
                ],
                "fixes": [
                    "使用 dict.get(key) 代替 dict[key]",
                    "检查键名拼写",
                    "使用 in 检查键是否存在"
                ],
                "auto_fix": False
            },
            
            "index_error": {
                "pattern": r"IndexError:\s*list index out of range",
                "description": "索引错误",
                "common_causes": [
                    "索引超出列表范围",
                    "访问空列表",
                    "索引计算错误"
                ],
                "fixes": [
                    "检查索引值是否在有效范围内",
                    "使用 for item in list 遍历",
                    "检查列表是否为空"
                ],
                "auto_fix": False
            },
            
            "zero_division": {
                "pattern": r"ZeroDivisionError:\s*(?:division by zero|integer division or modulo by zero)",
                "description": "除零错误",
                "common_causes": [
                    "除数为 0",
                    "模运算的模为 0"
                ],
                "fixes": [
                    "在除法前检查除数是否为 0",
                    "使用 try-except 捕获异常"
                ],
                "auto_fix": False
            },
            
            "value_error": {
                "pattern": r"ValueError:\s*(?:invalid literal|math domain error|too many values)",
                "description": "值错误",
                "common_causes": [
                    "转换的值格式不正确",
                    "数学函数定义域错误",
                    "解包的值数量不匹配"
                ],
                "fixes": [
                    "检查输入值的格式",
                    "检查数学函数的参数范围",
                    "检查解包的变量数量"
                ],
                "auto_fix": False
            },
            
            # ========== 系统错误 ==========
            "command_not_found": {
                "pattern": r"(?:command not found|no such file or directory|不是内部或外部命令)",
                "description": "命令未找到",
                "common_causes": [
                    "命令未安装",
                    "命令名拼写错误",
                    "PATH 环境变量问题"
                ],
                "fixes": [
                    "检查命令名拼写",
                    "使用 which/whereis 查找命令",
                    "安装缺失的软件包"
                ],
                "auto_fix": False
            },
            
            "connection_refused": {
                "pattern": r"(?:Connection refused|connection reset|network is unreachable)",
                "description": "连接被拒绝",
                "common_causes": [
                    "服务未启动",
                    "端口错误",
                    "防火墙阻止"
                ],
                "fixes": [
                    "检查服务是否运行：systemctl status",
                    "检查端口是否正确",
                    "检查防火墙设置：ufw status"
                ],
                "auto_fix": False
            },
        }
    
    # ========== 错误检测 ==========
    
    def detect_error(self, error_msg: str) -> Optional[Dict[str, Any]]:
        """检测错误类型"""
        for error_type, error_info in self.error_patterns.items():
            if re.search(error_info["pattern"], error_msg, re.IGNORECASE):
                # 提取额外信息
                match = re.search(error_info["pattern"], error_msg, re.IGNORECASE)
                extra_info = {}
                if match.groups():
                    extra_info["details"] = match.groups()
                
                return {
                    "type": error_type,
                    "description": error_info["description"],
                    "common_causes": error_info["common_causes"],
                    "fixes": error_info["fixes"],
                    "auto_fix": error_info["auto_fix"],
                    "extra_info": extra_info
                }
        
        # 未识别的错误
        return {
            "type": "unknown",
            "description": "未识别的错误类型",
            "common_causes": ["未知错误"],
            "fixes": [
                "查看完整错误信息",
                "搜索错误消息",
                "检查相关文档"
            ],
            "auto_fix": False
        }
    
    # ========== 生成修复建议 ==========
    
    def suggest_fix(self, error_msg: str) -> Dict[str, Any]:
        """生成修复建议"""
        error_info = self.detect_error(error_msg)
        
        result = {
            "error_message": error_msg[:200],  # 限制长度
            "detected_type": error_info["type"],
            "description": error_info["description"],
            "possible_causes": error_info["common_causes"],
            "suggested_fixes": error_info["fixes"],
            "can_auto_fix": error_info["auto_fix"],
            "auto_fix_code": None
        }
        
        # 针对特定错误生成代码示例
        if error_info["type"] == "syntax_error":
            result["example"] = """
# 错误示例
if x > 5  # 缺少冒号
    print(x)

# 正确示例
if x > 5:  # 添加冒号
    print(x)
"""
        
        elif error_info["type"] == "type_error":
            result["example"] = """
# 错误示例
age = 25
message = "Age: " + age  # TypeError

# 正确示例
age = 25
message = f"Age: {age}"  # 使用 f-string
# 或
message = "Age: " + str(age)  # 类型转换
"""
        
        elif error_info["type"] == "key_error":
            result["example"] = """
# 错误示例
data = {"name": "Alice"}
print(data["age"])  # KeyError

# 正确示例
data = {"name": "Alice"}
print(data.get("age"))  # 返回 None
# 或
print(data.get("age", "Unknown"))  # 返回默认值
# 或
if "age" in data:
    print(data["age"])
"""
        
        elif error_info["type"] == "file_not_found":
            result["example"] = """
# 错误示例
with open("data.txt") as f:  # 文件不存在
    content = f.read()

# 正确示例
import os
if os.path.exists("data.txt"):
    with open("data.txt") as f:
        content = f.read()
else:
    print("文件不存在")

# 或使用异常处理
try:
    with open("data.txt") as f:
        content = f.read()
except FileNotFoundError:
    print("文件不存在")
"""
        
        return result
    
    # ========== 自动修复 ==========
    
    def apply_fix(self, error_msg: str, code: str = None) -> Dict[str, Any]:
        """尝试自动修复"""
        error_info = self.detect_error(error_msg)
        
        result = {
            "error_type": error_info["type"],
            "can_fix": False,
            "fixed_code": None,
            "description": "",
            "manual_steps": error_info["fixes"]
        }
        
        # 目前只支持少数错误的自动修复
        if error_info["type"] == "file_not_found" and code:
            # 添加文件存在性检查
            result["can_fix"] = True
            result["fixed_code"] = f"""import os

# 添加文件存在性检查
if os.path.exists("FILE_PATH"):
{chr(10).join('    ' + line for line in code.split(chr(10)))}
else:
    print("文件不存在：FILE_PATH")
"""
            result["description"] = "已添加文件存在性检查"
        
        elif error_info["type"] == "key_error" and code:
            # 建议改用 .get() 方法
            result["can_fix"] = False  # 需要人工判断
            result["description"] = "建议使用 .get() 方法或检查键是否存在"
            result["suggestion"] = """
将 dict[key] 改为：
- dict.get(key) - 键不存在时返回 None
- dict.get(key, default) - 键不存在时返回默认值
- if key in dict: dict[key] - 先检查再访问
"""
        
        return result
    
    # ========== 常见错误库 ==========
    
    def common_errors(self) -> List[Dict[str, Any]]:
        """返回常见错误列表"""
        errors = []
        for error_type, info in self.error_patterns.items():
            errors.append({
                "type": error_type,
                "description": info["description"],
                "example_pattern": info["pattern"][:50] + "..."
            })
        return errors


# ========== 命令处理器 ==========

def quick_fix_command(args: Dict[str, Any]) -> str:
    """quick_fix 命令处理器"""
    fixer = QuickFixer()
    
    # --error <msg>: 分析错误
    if args.get("error"):
        error_msg = args["error"]
        result = fixer.suggest_fix(error_msg)
        return json.dumps(result, indent=2, ensure_ascii=False)
    
    # --file <path>: 分析文件中的错误
    elif args.get("file"):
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
        
        # 简单分析：查找明显的错误模式
        issues = []
        
        # 检查常见错误
        if "password = " in code:
            issues.append({
                "type": "security",
                "message": "发现硬编码密码，建议使用环境变量"
            })
        
        if "os.system(" in code:
            issues.append({
                "type": "security",
                "message": "使用 os.system 可能有命令注入风险，建议使用 subprocess"
            })
        
        if "import random" in code and "secret" in code.lower():
            issues.append({
                "type": "security",
                "message": "random 模块不适合加密用途，使用 secrets 模块"
            })
        
        return json.dumps({
            "file": file_path,
            "issues_found": len(issues),
            "issues": issues
        }, indent=2, ensure_ascii=False)
    
    # --auto: 自动模式（显示常见错误）
    elif args.get("auto"):
        errors = fixer.common_errors()
        return json.dumps({
            "common_errors": errors,
            "usage": "使用 /quick_fix --error '<error message>' 获取具体修复建议"
        }, indent=2, ensure_ascii=False)
    
    else:
        return json.dumps({
            "error": "请提供错误信息",
            "usage": """
/quick_fix --error "<error message>"    # 分析错误
/quick_fix --error "SyntaxError: invalid syntax"
/quick_fix --file <path>                # 分析文件
/quick_fix --auto                       # 显示常见错误
"""
        }, indent=2, ensure_ascii=False)


# ========== 导出 ==========

__all__ = ['QuickFixer', 'quick_fix_command']


if __name__ == "__main__":
    # 测试
    fixer = QuickFixer()
    
    print("=" * 60)
    print("Week 13 - Quick Fix 测试")
    print("=" * 60)
    
    test_errors = [
        "SyntaxError: invalid syntax",
        "KeyError: 'name'",
        "FileNotFoundError: [Errno 2] No such file or directory",
        "TypeError: can only concatenate str (not 'int') to str",
        "NameError: name 'x' is not defined",
    ]
    
    for error in test_errors:
        print(f"\n错误：{error}")
        result = fixer.suggest_fix(error)
        print(f"类型：{result['detected_type']}")
        print(f"描述：{result['description']}")
        print(f"可能原因：{', '.join(result['possible_causes'])}")
        print(f"修复建议：{', '.join(result['suggested_fixes'][:2])}")
        if "example" in result:
            print(f"示例：{result['example'][:100]}...")
