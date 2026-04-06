#!/usr/bin/env python3
"""
批量添加 Week 14 Day 2 新技能文件的 YAML front matter
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BASE_DIR))

# 新技能文件的 front matter 数据
WEEK14_DAY2_SKILLS = {
    'skill_change_detector.py': {
        'skill_name': 'skill_change_detector',
        'command': 'skill_reload',  # 主命令（关联的）
        'description': '技能热重载检测器（文件监视 + 自动重载）',
        'tags': ['hot-reload', 'dev', 'monitor']
    },
    'skill_usage_tracker.py': {
        'skill_name': 'skill_usage_tracker',
        'command': 'usage_stats',  # 主命令
        'description': '命令使用追踪器（调用次数、耗时、成功/失败统计）',
        'tags': ['usage', 'tracking', 'metrics', 'monitoring']
    },
    'skill_improver.py': {
        'skill_name': 'skill_improver',
        'command': 'skill_improve',  # 主命令
        'description': '技能进化建议器（基于 usage data 生成优化建议）',
        'tags': ['improve', 'optimization', 'recommendation']
    },
}


def add_front_matter(filepath: Path, info: dict):
    """为文件添加 front matter"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 如果已有 front matter，跳过
    if '"""---' in content[:500]:
        print(f"[跳过] {filepath.name} - 已有 front matter")
        return False
    
    # 生成 front matter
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
    
    new_content = f'"""{front_matter}"""\n\n' + content
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"[添加] {filepath.name} - skill: {info['skill_name']}, cmd: {info['command']}")
    return True


def main():
    print("批量添加 Week 14 Day 2 技能 YAML front matter")
    print("=" * 60)
    
    base_dir = BASE_DIR
    week14_dir = base_dir / 'enhancements' / 'week14_skills'
    
    if not week14_dir.exists():
        print(f"[错误] 目录不存在: {week14_dir}")
        return
    
    added = 0
    for filename, info in WEEK14_DAY2_SKILLS.items():
        filepath = week14_dir / filename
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
