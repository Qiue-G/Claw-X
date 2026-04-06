#!/usr/bin/env python3
"""
修正技能文件的 YAML front matter 中的命令名

根据实际注册的命令名，更新 commands 字段。
"""

import sys
import os
from pathlib import Path
import re

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# 文件名到实际命令名的映射（根据 week12_skills/week13_skills 实现）
COMMAND_MAPPING = {
    # Week 12
    'skillify_tool.py': 'skillify',
    'verify_command.py': 'verify_task',
    'config_updater.py': 'update_config',
    'week12_patch.py': None,  # 补丁文件不注册命令
    
    # Week 13 Part A
    'debug_enhanced.py': 'debug_enhanced',
    'batch_execute.py': 'batch_run',
    'code_review.py': 'code_review',
    'quick_fix.py': 'quick_fix',
    
    # Week 13 Part B
    'remember.py': 'memory_review',
    'memory_search.py': 'memory_search',
    'memory_cleanup.py': 'memory_cleanup',
    
    # Week 13 Part C
    'web_scraper.py': 'web_scraper',
    'stuck_helper.py': 'stuck_help',
    'simplify.py': 'simplify',
    'week13_patch.py': None,
    
    # Week 14 (future)
    # 'commit.py': 'commit',
    # 'push.py': 'push',
}

def fix_front_matter(filepath: Path):
    """修正文件中的 front matter"""
    filename = filepath.name
    
    # 获取实际命令名
    command_name = COMMAND_MAPPING.get(filename)
    if command_name is None:
        print(f"[跳过] {filename} - 不是技能文件（补丁或未知）")
        return False
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 找到 front matter 区域
    if '"""---' not in content:
        print(f"[警告] {filename} - 没有 front matter")
        return False
    
    # 提取 YAML 部分
    start = content.find('"""---') + 5
    end = content.find('"""', start)
    if end == -1:
        print(f"[错误] {filename} - front matter 格式错误")
        return False
    
    yaml_part = content[start:end].strip()
    
    # 替换 commands 字段
    # 使用正则确保只替换 commands: 那一行
    pattern = r'^(commands:\s*\[).*?(\])$'
    replacement = f"\\1\"{command_name}\"\\2"
    
    new_yaml = re.sub(pattern, replacement, yaml_part, flags=re.MULTILINE)
    
    if new_yaml == yaml_part:
        # 可能没有 commands 行，添加一个
        new_yaml = new_yaml.rstrip() + f'\ncommands: ["{command_name}"]'
    
    # 重建内容
    new_content = content[:start] + new_yaml + content[end:]
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"[修正] {filename} - commands: {command_name}")
    return True


def main():
    print("修正技能 YAML front matter 命令名")
    print("=" * 60)
    
    base_dir = BASE_DIR
    corrected = 0
    
    # 扫描所有技能目录
    for skill_dir in ['enhancements/week12_skills', 'enhancements/week13_skills']:
        dir_path = base_dir / skill_dir
        if not dir_path.exists():
            continue
        
        py_files = list(dir_path.glob('*.py'))
        for py_file in py_files:
            try:
                if fix_front_matter(py_file):
                    corrected += 1
            except Exception as e:
                print(f"[错误] {py_file.name}: {e}")
    
    print("=" * 60)
    print(f"✅ 已修正: {corrected} 个文件")


if __name__ == "__main__":
    main()
