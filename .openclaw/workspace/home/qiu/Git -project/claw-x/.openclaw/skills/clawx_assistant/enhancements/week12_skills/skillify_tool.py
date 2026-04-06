"""---
---
name: skillify_tool
version: "1.0.0"
description: skillify_tool 技能
author: ClawX Team
tags: ["skillify_tool"]
commands: ["skillify"]
---"""

# -*- coding: utf-8 -*-
"""
Week 12: 技能导出工具
功能：将当前会话/对话导出为 reusable skill 包
支持模式：
  - full: 完整技能包（.tar.gz + SKILL.md + 代码）
  - lite: 轻量模板（仅 SKILL.md + 配置）
"""

import os
import json
import tarfile
import shutil
from datetime import datetime
from typing import Dict, List, Any, Optional


class SkillExporter:
    """技能导出器"""
    
    def __init__(self, base_dir: str = None):
        """
        初始化导出器
        
        Args:
            base_dir: 基础目录，默认为 /tmp/clawx-exports
        """
        self.base_dir = base_dir or "/tmp/clawx-exports"
        self.sessions_dir = os.path.join(self.base_dir, "sessions")
        os.makedirs(self.base_dir, exist_ok=True)
        os.makedirs(self.sessions_dir, exist_ok=True)
    
    def export_full(self, session_id: str, output_dir: str, metadata: Dict = None) -> str:
        """
        导出完整技能包（.tar.gz）
        
        Args:
            session_id: 会话 ID
            output_dir: 输出目录
            metadata: 元数据（可选）
            
        Returns:
            输出的.tar.gz 文件路径
        """
        # 创建临时工作目录
        work_dir = os.path.join(self.base_dir, f"skill_{session_id}")
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
        os.makedirs(work_dir, exist_ok=True)
        
        # 提取会话内容
        session_data = self._extract_session(session_id)
        
        # 生成技能元数据
        skill_metadata = self._generate_metadata(session_data, metadata)
        
        # 生成 SKILL.md
        skill_md_path = self._generate_skill_md(work_dir, skill_metadata)
        
        # 提取命令和工具
        commands_file = self._extract_commands(work_dir, session_data)
        tools_file = self._extract_tools(work_dir, session_data)
        
        # 复制相关代码文件（如果有）
        self._copy_source_files(work_dir, session_data)
        
        # 打包为.tar.gz
        tarball_path = self._create_tarball(work_dir, output_dir, skill_metadata['name'])
        
        # 清理临时目录
        shutil.rmtree(work_dir)
        
        return tarball_path
    
    def export_lite(self, session_id: str, output_dir: str, metadata: Dict = None) -> str:
        """
        导出轻量模板（仅 SKILL.md + 配置）
        
        Args:
            session_id: 会话 ID
            output_dir: 输出目录
            metadata: 元数据（可选）
            
        Returns:
            SKILL.md 文件路径
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # 提取会话内容
        session_data = self._extract_session(session_id)
        
        # 生成技能元数据
        skill_metadata = self._generate_metadata(session_data, metadata)
        
        # 生成 SKILL.md
        skill_md_path = self._generate_skill_md(output_dir, skill_metadata)
        
        # 生成配置模板
        config_path = self._generate_config_template(output_dir, skill_metadata)
        
        return skill_md_path
    
    def _extract_session(self, session_id: str) -> Dict:
        """
        提取会话内容
        
        Args:
            session_id: 会话 ID
            
        Returns:
            会话数据字典
        """
        # TODO: 集成 PersistentSessionManager
        # 这里先返回模拟数据
        return {
            'session_id': session_id,
            'messages': [],
            'commands_used': [],
            'tools_used': [],
            'created_at': datetime.now().isoformat()
        }
    
    def _generate_metadata(self, session_data: Dict, custom_metadata: Dict = None) -> Dict:
        """
        生成技能元数据
        
        Args:
            session_data: 会话数据
            custom_metadata: 自定义元数据
            
        Returns:
            元数据字典
        """
        metadata = {
            'name': f"skill_{session_data['session_id']}",
            'version': '1.0.0',
            'description': f"从会话 {session_data['session_id']} 自动生成的技能",
            'author': 'user',
            'created_at': datetime.now().isoformat(),
            'commands': session_data.get('commands_used', []),
            'tools': session_data.get('tools_used', []),
            'dependencies': ['clawx_assistant>=1.0.0'],
            'tags': ['auto-generated', 'session-export']
        }
        
        # 合并自定义元数据
        if custom_metadata:
            metadata.update(custom_metadata)
        
        return metadata
    
    def _generate_skill_md(self, work_dir: str, metadata: Dict) -> str:
        """
        生成 SKILL.md 文件
        
        Args:
            work_dir: 工作目录
            metadata: 元数据
            
        Returns:
            SKILL.md 文件路径
        """
        skill_md_path = os.path.join(work_dir, "SKILL.md")
        
        # YAML front matter
        yaml_front = f"""---
name: {metadata['name']}
version: {metadata['version']}
description: {metadata['description']}
author: {metadata['author']}
created_at: {metadata['created_at']}
tags: {', '.join(metadata['tags'])}
dependencies: {', '.join(metadata['dependencies'])}
---

"""
        
        # 正文内容
        content = f"""# {metadata['name']}

{metadata['description']}

## 元数据

- **版本**: {metadata['version']}
- **作者**: {metadata['author']}
- **创建时间**: {metadata['created_at']}
- **标签**: {', '.join(metadata['tags'])}
- **依赖**: {', '.join(metadata['dependencies'])}

## 命令列表

"""
        
        # 命令列表
        if metadata['commands']:
            for cmd in metadata['commands']:
                content += f"- `/{cmd}`\n"
        else:
            content += "*暂无命令*\n"
        
        content += "\n## 工具列表\n\n"
        
        # 工具列表
        if metadata['tools']:
            for tool in metadata['tools']:
                content += f"- `{tool}`\n"
        else:
            content += "*暂无工具*\n"
        
        content += "\n## 使用说明\n\n"
        content += "此技能从 ClawX 会话自动生成，包含以下能力：\n\n"
        content += "1. 命令执行\n"
        content += "2. 工具调用\n"
        content += "3. 会话管理\n\n"
        
        content += "## 安装方法\n\n"
        content += "```bash\n"
        content += "# 将技能包复制到 ClawX skills 目录\n"
        content += f"cp {metadata['name']}.tar.gz /path/to/.openclaw/skills/\n"
        content += "tar -xzf {name}.tar.gz\n"
        content += "```\n\n"
        
        content += "## 验证\n\n"
        content += "```bash\n"
        content += "# 在 ClawX 中重新加载插件\n"
        content += "/reload-plugins\n"
        content += "```\n"
        
        # 写入文件
        with open(skill_md_path, 'w', encoding='utf-8') as f:
            f.write(yaml_front + content)
        
        return skill_md_path
    
    def _extract_commands(self, work_dir: str, session_data: Dict) -> str:
        """
        提取会话中的命令
        
        Args:
            work_dir: 工作目录
            session_data: 会话数据
            
        Returns:
            commands.json 文件路径
        """
        commands_file = os.path.join(work_dir, "commands.json")
        
        commands = session_data.get('commands_used', [])
        
        with open(commands_file, 'w', encoding='utf-8') as f:
            json.dump(commands, f, indent=2, ensure_ascii=False)
        
        return commands_file
    
    def _extract_tools(self, work_dir: str, session_data: Dict) -> str:
        """
        提取会话中的工具
        
        Args:
            work_dir: 工作目录
            session_data: 会话数据
            
        Returns:
            tools.json 文件路径
        """
        tools_file = os.path.join(work_dir, "tools.json")
        
        tools = session_data.get('tools_used', [])
        
        with open(tools_file, 'w', encoding='utf-8') as f:
            json.dump(tools, f, indent=2, ensure_ascii=False)
        
        return tools_file
    
    def _copy_source_files(self, work_dir: str, session_data: Dict):
        """
        复制相关源代码文件
        
        Args:
            work_dir: 工作目录
            session_data: 会话数据
        """
        # TODO: 分析会话中提到的文件并复制
        pass
    
    def _create_tarball(self, work_dir: str, output_dir: str, skill_name: str) -> str:
        """
        打包为.tar.gz
        
        Args:
            work_dir: 工作目录
            output_dir: 输出目录
            skill_name: 技能名称
            
        Returns:
            .tar.gz 文件路径
        """
        os.makedirs(output_dir, exist_ok=True)
        
        tarball_path = os.path.join(output_dir, f"{skill_name}.tar.gz")
        
        with tarfile.open(tarball_path, "w:gz") as tar:
            for item in os.listdir(work_dir):
                item_path = os.path.join(work_dir, item)
                tar.add(item_path, arcname=item)
        
        return tarball_path
    
    def _generate_config_template(self, output_dir: str, metadata: Dict) -> str:
        """
        生成配置模板
        
        Args:
            output_dir: 输出目录
            metadata: 元数据
            
        Returns:
            config.yaml 文件路径
        """
        config_path = os.path.join(output_dir, "config.yaml")
        
        config_content = f"""# {metadata['name']} 配置模板

skill:
  name: {metadata['name']}
  version: {metadata['version']}
  enabled: true

commands:
  # 在此定义命令
  - name: example_command
    handler: example_handler
    description: 示例命令

tools:
  # 在此定义工具
  - name: example_tool
    class: ExampleTool
    description: 示例工具
"""
        
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        return config_path


def skillify_command(args, context) -> Dict:
    """
    skillify 命令处理函数
    
    Args:
        args: 命令参数
        context: 上下文
        
    Returns:
        执行结果
    """
    mode = args.get('mode', 'full')
    session_id = args.get('session', None)
    output_dir = args.get('output', '/tmp/clawx-exports')
    
    # 获取当前会话 ID（如果没有指定）
    if not session_id:
        # TODO: 从 context 获取当前会话 ID
        session_id = "current_session"
    
    # 创建导出器
    exporter = SkillExporter()
    
    try:
        if mode == 'full':
            # 完整导出
            tarball_path = exporter.export_full(session_id, output_dir)
            return {
                'status': 'success',
                'message': f'技能包已导出：{tarball_path}',
                'mode': 'full',
                'file': tarball_path,
                'session_id': session_id
            }
        elif mode == 'lite':
            # 轻量导出
            skill_md_path = exporter.export_lite(session_id, output_dir)
            return {
                'status': 'success',
                'message': f'技能模板已导出：{skill_md_path}',
                'mode': 'lite',
                'file': skill_md_path,
                'session_id': session_id
            }
        else:
            return {
                'status': 'error',
                'message': f'未知的导出模式：{mode}，支持 full/lite'
            }
    except Exception as e:
        return {
            'status': 'error',
            'message': f'导出失败：{str(e)}',
            'error': str(e)
        }


# 导出函数
def apply_week12_skillify(EnhancedSuXiao_class, EnhancedYunisi_class):
    """
    应用 Week 12 skillify 补丁
    
    Args:
        EnhancedSuXiao_class: EnhancedSuXiao 类
        EnhancedYunisi_class: EnhancedYunisi 类
    """
    print("  📦 应用 skillify 补丁...")
    
    # 为两个 Agent 注册 skillify 命令
    for agent_class in [EnhancedSuXiao_class, EnhancedYunisi_class]:
        if hasattr(agent_class, 'command_system'):
            agent_class.command_system.register_command(
                'skillify',
                skillify_command,
                description='导出当前会话为技能包',
                examples=[
                    'skillify --mode full',
                    'skillify --mode lite',
                    'skillify --session <session_id>'
                ]
            )
    
    print("  ✅ skillify 命令已注册")
    return True
