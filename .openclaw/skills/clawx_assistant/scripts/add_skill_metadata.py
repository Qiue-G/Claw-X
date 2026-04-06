#!/usr/bin/env python3
"""
批量添加/更新技能 YAML front matter

扫描 enhancements/ 目录下的所有技能 .py 文件，为没有 front matter 的文件添加默认元数据。

用法：
    cd /path/to/clawx_assistant
    python3 scripts/add_skill_metadata.py
"""

import sys
import os
from pathlib import Path
import re

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# 技能目录扫描列表
SKILL_DIRS = [
    'enhancements/week12_skills',
    'enhancements/week13_skills',
    # Week 14 技能会自动包含
]

# 已存在 front matter 的文件不需要处理
FRONT_MATTER_MARKER = '"""---'


def has_front_matter(filepath: Path) -> bool:
    """检查文件是否已有 YAML front matter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        first_lines = ''.join([f.readline() for _ in range(10)])
    return FRONT_MATTER_MARKER in first_lines or first_lines.strip().startswith('"""')


def extract_command_name(filename: str) -> str:
    """从文件名提取命令名"""
    # 移除 _command 后缀，转换为命令名
    name = filename.replace('_command.py', '').replace('.py', '')
    return name


def generate_front_matter(command_name: str, skill_name: str = None) -> str:
    """生成 YAML front matter"""
    if not skill_name:
        skill_name = command_name
    
    yaml_content = f"""---
name: {skill_name}
version: "1.0.0"
description: {skill_name} 技能
author: ClawX Team
tags: ["{skill_name}"]
commands: ["{command_name}"]
---
"""
    return yaml_content


def update_file_with_front_matter(filepath: Path):
    """为文件添加 front matter（保留原有 docstring）"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 如果已经有 front matter，跳过
    if has_front_matter(filepath):
        print(f"[跳过] {filepath.name} - 已有 front matter")
        return False
    
    # 提取原有的第一段 docstring（如果是的话）
    original_docstring = ''
    if content.strip().startswith('"""'):
        end_doc = content.find('"""', 3)
        if end_doc != -1:
            original_docstring = content[3:end_doc].strip()
            content = content[end_doc+3:].lstrip()
    
    # 生成新的 front matter
    command_name = extract_command_name(filepath.name)
    front_matter = generate_front_matter(command_name)
    
    # 组合新内容
    new_content = f'"""---\n{front_matter}"""\n\n'
    if original_docstring:
        new_content += f'"""\n{original_docstring}\n"""\n\n'
    
    new_content += content
    
    # 写回文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"[添加] {filepath.name} - 命令: {command_name}")
    return True


def main():
    print("批量添加技能 YAML front matter")
    print("=" * 60)
    
    base_dir = BASE_DIR
    updated_count = 0
    skipped_count = 0
    
    for skill_dir in SKILL_DIRS:
        dir_path = base_dir / skill_dir
        if not dir_path.exists():
            print(f"[警告] 目录不存在: {skill_dir}")
            continue
        
        py_files = list(dir_path.glob('*.py'))
        for py_file in py_files:
            # 跳过 __init__.py
            if py_file.name == '__init__.py':
                continue
            
            try:
                if has_front_matter(py_file):
                    skipped_count += 1
                else:
                    if update_file_with_front_matter(py_file):
                        updated_count += 1
            except Exception as e:
                print(f"[错误] {py_file.name}: {e}")
    
    print("=" * 60)
    print(f"✅ 已更新: {updated_count} 个文件")
    print(f"⏭️  已跳过: {skipped_count} 个文件（已有 front matter）")
    print("完成！")


if __name__ == "__main__":
    main()
