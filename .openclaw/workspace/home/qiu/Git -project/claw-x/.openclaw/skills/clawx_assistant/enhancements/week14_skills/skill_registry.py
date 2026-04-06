"""
Week 14 - Skill Registry
技能注册表系统

职责:
- 统一注册所有技能
- 管理技能元数据（YAML front matter）
- 提供技能查询和发现接口
- 支持技能导出（元数据、命令列表）

设计:
- 单例模式，全局一个 Registry 实例
- 在 load_all_patches.py 最后调用 registry.register_all()
"""

import os
import yaml
import importlib
import inspect
from pathlib import Path
from typing import Dict, List, Any, Optional, TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    # 仅用于类型检查，避免循环导入
    from enhancements.week14_skills.skill_change_detector import SkillChangeDetector
    from enhancements.week14_skills.skill_usage_tracker import SkillUsageTracker
    from enhancements.week14_skills.skill_improver import SkillImprover


class SkillMetadata:
    """技能元数据"""
    
    def __init__(self, name: str, version: str, description: str, **kwargs):
        self.name = name
        self.version = version
        self.description = description
        self.author = kwargs.get('author', 'ClawX Team')
        self.tags = kwargs.get('tags', [])
        self.dependencies = kwargs.get('dependencies', [])
        self.commands = kwargs.get('commands', [])
        self.permissions = kwargs.get('permissions', [])
        self.long_description = kwargs.get('long_description', '')
        self.created_at = kwargs.get('created_at', datetime.now().isoformat())
        self.updated_at = kwargs.get('updated_at', datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'name': self.name,
            'version': self.version,
            'description': self.description,
            'author': self.author,
            'tags': self.tags,
            'dependencies': self.dependencies,
            'commands': self.commands,
            'permissions': self.permissions,
            'long_description': self.long_description,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    def to_yaml(self) -> str:
        """导出为 YAML front matter"""
        data = {k: v for k, v in self.to_dict().items() if v is not None}
        return yaml.dump(data, default_flow_style=False, allow_unicode=True)


class SkillRegistry:
    """技能注册表（单例）"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._skills = {}  # name -> metadata
            cls._instance._command_to_skill = {}  # command -> skill name
        return cls._instance
    
    def register(self, metadata: SkillMetadata, commands: List[str] = None):
        """
        注册一个技能
        
        Args:
            metadata: 技能元数据
            commands: 该技能提供的命令列表（如果不传则从 metadata.commands 读取）
        """
        if commands is None:
            commands = metadata.commands
        
        # 存入技能注册表
        self._skills[metadata.name] = metadata
        
        # 建立命令 -> 技能映射
        for cmd in commands:
            self._command_to_skill[cmd] = metadata.name
        
        print(f"[SkillRegistry] 注册技能: {metadata.name} v{metadata.version} ({len(commands)} 个命令)")
    
    def unregister(self, skill_name: str):
        """取消注册"""
        if skill_name in self._skills:
            metadata = self._skills[skill_name]
            for cmd in metadata.commands:
                self._command_to_skill.pop(cmd, None)
            del self._skills[skill_name]
            print(f"[SkillRegistry] 取消注册: {skill_name}")
    
    def get(self, skill_name: str) -> Optional[SkillMetadata]:
        """获取技能元数据"""
        return self._skills.get(skill_name)
    
    def get_by_command(self, command_name: str) -> Optional[SkillMetadata]:
        """根据命令名找到技能"""
        skill_name = self._command_to_skill.get(command_name)
        if skill_name:
            return self._skills.get(skill_name)
        return None
    
    def list_skills(self) -> List[Dict[str, Any]]:
        """列出所有技能（字典格式）"""
        return [m.to_dict() for m in self._skills.values()]
    
    def list_commands(self) -> List[str]:
        """列出所有已注册的命令"""
        return list(self._command_to_skill.keys())
    
    def find_by_tag(self, tag: str) -> List[SkillMetadata]:
        """按标签查找技能"""
        return [m for m in self._skills.values() if tag in m.tags]
    
    def find_by_name_pattern(self, pattern: str) -> List[SkillMetadata]:
        """按名称模式查找（模糊匹配）"""
        pattern_lower = pattern.lower()
        return [m for m in self._skills.values() if pattern_lower in m.name.lower()]
    
    def export_all_metadata(self, output_dir: str = None) -> str:
        """
        导出所有技能元数据为 YAML
        
        Args:
            output_dir: 输出目录，如果提供则同时写入文件
        
        Returns:
            合并的 YAML 字符串
        """
        all_metadata = {
            'registry_version': '1.0',
            'generated_at': datetime.now().isoformat(),
            'skills': [m.to_dict() for m in self._skills.values()]
        }
        
        yaml_str = yaml.dump(all_metadata, default_flow_style=False, allow_unicode=True)
        
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            output_file = Path(output_dir) / 'skills_metadata.yaml'
            output_file.write_text(yaml_str, encoding='utf-8')
            print(f"[SkillRegistry] 元数据已导出到: {output_file}")
        
        return yaml_str
    
    def get_stats(self) -> Dict[str, Any]:
        """获取注册表统计"""
        total_commands = sum(len(m.commands) for m in self._skills.values())
        tags = {}
        for m in self._skills.values():
            for tag in m.tags:
                tags[tag] = tags.get(tag, 0) + 1
        
        return {
            'total_skills': len(self._skills),
            'total_commands': total_commands,
            'tags_distribution': tags,
            'skills': [m.name for m in self._skills.values()]
        }


# 全局单例
_skill_registry = SkillRegistry()


def get_skill_registry() -> SkillRegistry:
    """获取全局技能注册表实例"""
    return _skill_registry


def register_skill(metadata: SkillMetadata, commands: List[str] = None):
    """快捷注册函数"""
    get_skill_registry().register(metadata, commands)


def load_skill_metadata_from_file(filepath: str) -> SkillMetadata:
    """
    从 Python 文件的 docstring 解析 YAML front matter
    
    Args:
        filepath: Python 文件路径
        
    Returns:
        SkillMetadata 对象
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取顶部的 docstring
    if '"""' in content:
        start = content.find('"""')
        end = content.find('"""', start + 3)
        if start != -1 and end != -1:
            docstring = content[start+3:end].strip()
        else:
            docstring = ''
    else:
        docstring = ''
    
    # 检查是否有 YAML front matter（--- 分隔符）
    if docstring.startswith('---'):
        yaml_end = docstring.find('---', 3)
        if yaml_end != -1:
            yaml_str = docstring[3:yaml_end].strip()
            metadata_dict = yaml.safe_load(yaml_str) if yaml_str else {}
        else:
            metadata_dict = {}
    else:
        # 没有 front matter，尝试从内容推断
        metadata_dict = {}
    
    # 提取命令列表（通过简单的正则或命名约定）
    # 这里简化处理：从文件名或命令注释中提取
    filename = Path(filepath).stem
    command_name = filename.replace('_command', '')
    
    # 填充默认值
    metadata_dict.setdefault('name', command_name)
    metadata_dict.setdefault('version', '1.0.0')
    metadata_dict.setdefault('description', f'{command_name} 技能')
    metadata_dict.setdefault('commands', [command_name])
    
    return SkillMetadata(**metadata_dict)


if __name__ == "__main__":
    print("Skill Registry 测试")
    print("=" * 60)
    
    # 创建测试技能
    test_metadata = SkillMetadata(
        name='test_skill',
        version='1.0.0',
        description='测试技能',
        tags=['test', 'demo'],
        commands=['test_cmd']
    )
    
    registry = get_skill_registry()
    registry.register(test_metadata)
    
    print("\n已注册技能:")
    for skill in registry.list_skills():
        print(f" - {skill['name']} v{skill['version']}")
    
    print("\n命令列表:")
    print(registry.list_commands())
    
    print("\n统计:", registry.get_stats())


# ============================================
# Week 14 Day 2 集成 - 统一访问器
# ============================================
# 注意：为避免循环导入，各组件在函数内延迟导入


def get_change_detector(agent=None, start_watch: bool = False) -> Optional[Any]:
    """
    获取 SkillChangeDetector 实例
    
    Args:
        agent: agent 实例（首次创建时传入）
        start_watch: 是否启动自动监视
        
    Returns:
        SkillChangeDetector 实例（或 None）
    """
    try:
        from enhancements.week14_skills.skill_change_detector import get_skill_change_detector
        return get_skill_change_detector(agent, start_watch)
    except ImportError:
        return None


def get_usage_tracker_instance(storage_path: Optional[Path] = None) -> Optional[Any]:
    """
    获取 SkillUsageTracker 实例
    
    Args:
        storage_path: 存储路径
        
    Returns:
        SkillUsageTracker 实例
    """
    try:
        from enhancements.week14_skills.skill_usage_tracker import get_usage_tracker
        return get_usage_tracker(storage_path)
    except ImportError:
        return None


def get_skill_improver_instance() -> Optional[Any]:
    """
    获取 SkillImprover 实例
    
    Returns:
        SkillImprover 实例
    """
    try:
        from enhancements.week14_skills.skill_improver import get_skill_improver
        return get_skill_improver()
    except ImportError:
        return None


__all__ = [
    'SkillMetadata',
    'SkillRegistry',
    'get_skill_registry',
    'SkillChangeDetector',
    'SkillUsageTracker',
    'SkillImprover',
    'get_change_detector',
    'get_usage_tracker_instance',
    'get_skill_improver_instance'
]
