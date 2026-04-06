"""---
name: config_validate
version: "1.0.0"
description: 配置文件验证（YAML/JSON schema 检查）
author: ClawX Team
tags: ['config', 'validate', 'yaml', 'json']
commands: ["config_validate"]
---"""

"""
config_validate - 配置文件验证（YAML/JSON schema 检查）
"""

def config_validate_command(args: dict = None, context=None):
    """
    配置文件验证
    
    参数:
        args: 参数字典，支持以下键:
            - command: 命令参数字符串（如 '--file path'）
            - 其他结构化参数（直接传字典时无需 command）
    
    返回:
        dict: 验证结果统计
    """
    import subprocess
    import shlex
    import os
    import json
    import yaml
    from pathlib import Path
    
    # 从 args 提取命令字符串
    arg_string = args.get('command', '') if isinstance(args, dict) else str(args)
    parts = shlex.split(arg_string) if arg_string else []
    
    target_file = None
    target_dir = None
    schema_file = None
    strict_mode = False

    i = 0
    while i < len(parts):
        if parts[i] == '--file' and i + 1 < len(parts):
            target_file = parts[i + 1]
            i += 2
        elif parts[i] == '--dir' and i + 1 < len(parts):
            target_dir = parts[i + 1]
            i += 2
        elif parts[i] == '--schema' and i + 1 < len(parts):
            schema_file = parts[i + 1]
            i += 2
        elif parts[i] == '--strict':
            strict_mode = True
            i += 1
        else:
            i += 1
    
    if not target_file and not target_dir:
        return {"error": "必须指定 --file 或 --dir 参数"}
    
    if target_file and target_dir:
        return {"error": "不能同时指定 --file 和 --dir"}
    
    # 加载 schema（如果提供）
    schema = None
    if schema_file:
        try:
            with open(schema_file, 'r') as f:
                if schema_file.endswith('.json'):
                    schema = json.load(f)
                else:
                    # YAML schema 也按 JSON 处理
                    schema = yaml.safe_load(f)
        except Exception as e:
            return {"error": f"加载 schema 失败: {str(e)}"}
    
    # 验证逻辑
    results = {
        "total": 0,
        "valid": 0,
        "invalid": 0,
        "errors": []
    }
    
    files_to_check = []
    if target_file:
        files_to_check.append(Path(target_file))
    if target_dir:
        dir_path = Path(target_dir)
        if dir_path.exists():
            for ext in ['.yaml', '.yml', '.json']:
                files_to_check.extend(dir_path.glob(f'**/*{ext}'))
    
    for filepath in files_to_check:
        results["total"] += 1
        try:
            with open(filepath, 'r') as f:
                if filepath.suffix in ['.yaml', '.yml']:
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)
            
            # 基本验证
            if not isinstance(data, dict):
                raise ValueError("配置文件必须是字典格式")
            
            # Schema 验证
            if schema:
                # 这里简化：只检查顶层键
                required = schema.get('required', [])
                for key in required:
                    if key not in data:
                        raise ValueError(f"缺少必需字段: {key}")
            
            results["valid"] += 1
            
        except Exception as e:
            results["invalid"] += 1
            results["errors"].append({
                "file": str(filepath),
                "error": str(e)
            })
    
    # 输出结果
    if results["invalid"] == 0:
        return {
            "success": True,
            "output": f"✅ 配置文件验证通过\n📊 总计: {results['total']} 个文件\n✅ 有效: {results['valid']}",
            "total": results["total"],
            "valid": results["valid"],
            "invalid": results["invalid"]
        }
    else:
        return {
            "success": False,
            "output": f"❌ 配置文件验证失败\n📊 总计: {results['total']} 个文件\n✅ 有效: {results['valid']}\n❌ 无效: {results['invalid']}",
            "total": results["total"],
            "valid": results["valid"],
            "invalid": results["invalid"],
            "errors": results["errors"][:10]  # 只返回前10个错误
        }
