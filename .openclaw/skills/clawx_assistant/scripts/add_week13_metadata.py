#!/usr/bin/env python3
"""
为 Week 13 所有技能文件批量添加正确的 YAML front matter
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# 完整的文件名到命令名和 skill 名映射
SKILL_INFO = {
    # Part A
    'debug_enhanced.py': {
        'skill_name': 'debug_enhanced',
        'command': 'debug_enhanced',
        'description': '系统诊断工具（集成 ps/top/env）',
        'tags': ['debug', 'system', 'diagnosis']
    },
    'batch_execute.py': {
        'skill_name': 'batch_execute',
        'command': 'batch_run',
        'description': '批量执行多个命令',
        'tags': ['batch', 'execute', 'parallel']
    },
    'code_review.py': {
        'skill_name': 'code_review',
        'command': 'code_review',
        'description': '代码审查工具（质量 + 安全 + 风格 + 性能）',
        'tags': ['code', 'review', 'quality', 'security']
    },
    'quick_fix.py': {
        'skill_name': 'quick_fix',
        'command': 'quick_fix',
        'description': '快速修复常见错误',
        'tags': ['fix', 'error', 'repair']
    },
    # Part B
    'remember.py': {
        'skill_name': 'remember',
        'command': 'memory_review',
        'description': '记忆审查工具',
        'tags': ['memory', 'review', 'inspect']
    },
    'memory_search.py': {
        'skill_name': 'memory_search',
        'command': 'memory_search',
        'description': '记忆搜索工具（关键词/时间范围/语义）',
        'tags': ['memory', 'search', 'query']
    },
    'memory_cleanup.py': {
        'skill_name': 'memory_cleanup',
        'command': 'memory_cleanup',
        'description': '记忆清理工具（过期/相似/低重要性）',
        'tags': ['memory', 'cleanup', 'maintenance']
    },
    # Part C
    'web_scraper.py': {
        'skill_name': 'web_scraper',
        'command': 'web_scraper',
        'description': '网页抓取工具（增强版 web_search）',
        'tags': ['web', 'scrape', 'fetch']
    },
    'stuck_helper.py': {
        'skill_name': 'stuck_helper',
        'command': 'stuck_help',
        'description': '卡住求助工具',
        'tags': ['help', 'stuck', 'assistance']
    },
    'simplify.py': {
        'skill_name': 'simplify',
        'command': 'simplify',
        'description': '简化任务描述工具',
        'tags': ['simplify', 'task', 'reduce']
    },
}


def add_front_matter(filepath: Path, info: dict):
    """为文件添加 front matter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 如果已经有 front matter，跳过
    if '"""---' in content[:500]:
        print(f"[跳过] {filepath.name} - 已有 front matter")
        return False
    
    # 生成 front matter YAML
    yaml_lines = [
        '---',
        f'name: {info["skill_name"]}',
        'version: "1.0.0"',
        f'description: {info["description"]}',
        'author: ClawX Team',
        f'tags: {info["tags"]}',
        f'commands: ["{info["command"]}"]',
        '---'
    ]
    front_matter = '\n'.join(yaml_lines)
    
    # 在原文件开头插入 front matter docstring
    new_content = f'"""{front_matter}"""\n\n' + content
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"[添加] {filepath.name} - skill: {info['skill_name']}, cmd: {info['command']}")
    return True


def main():
    print("批量添加 Week 13 技能 YAML front matter")
    print("=" * 60)
    
    base_dir = BASE_DIR
    week13_dir = base_dir / 'enhancements' / 'week13_skills'
    
    if not week13_dir.exists():
        print(f"[错误] 目录不存在: {week13_dir}")
        return
    
    added = 0
    for filename, info in SKILL_INFO.items():
        filepath = week13_dir / filename
        if filepath.exists():
            try:
                if add_front_matter(filepath, info):
                    added += 1
            except Exception as e:
                print(f"[错误] {filename}: {e}")
        else:
            print(f"[警告] 文件不存在: {filename}")
    
    print("=" * 60)
    print(f"✅ 已添加: {added} 个文件的 front matter")


if __name__ == "__main__":
    main()
