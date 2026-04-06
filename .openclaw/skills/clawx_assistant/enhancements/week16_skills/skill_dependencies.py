"""---
name: skill_dependencies
version: "1.0.0"
description: 技能依赖管理与分析系统
author: ClawX Team
tags: ['system', 'dependencies', 'management']
commands: ["skill_deps", "skill_check"]
---"""

"""
技能依赖管理系统

功能:
- 解析技能 YAML front matter 中的依赖声明
- 构建依赖图并检测循环依赖
- 版本约束检查（SemVer 简化版）
- 提供依赖报告和拓扑排序
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
import re


@dataclass
class SkillDependency:
    """单个依赖描述"""
    skill_name: str
    version_constraint: str = "*"  # "*", ">=1.0.0", "<2.0.0"
    required: bool = True


@dataclass
class DependencyNode:
    """依赖图节点"""
    skill_name: str
    version: str = "1.0.0"
    dependencies: List[SkillDependency] = field(default_factory=list)
    dependents: List[str] = field(default_factory=list)
    loaded: bool = False


class DependencyManager:
    """依赖管理器"""
    
    def __init__(self, registry=None):
        self.registry = registry
        self.nodes: Dict[str, DependencyNode] = {}
        self.issues: List[Dict] = []
    
    def load_from_registry(self):
        """从 Skill Registry 加载所有技能及其依赖"""
        # 尝试获取全局 registry 实例
        try:
            from enhancements.week14_skills.skill_registry import SkillRegistry
            registry = SkillRegistry()
        except ImportError:
            registry = None
        
        if not registry or not hasattr(registry, '_skills'):
            return False
        
        # 遍历所有已注册技能
        for skill_name, metadata in registry._skills.items():
            node = DependencyNode(
                skill_name=skill_name,
                version=metadata.version
            )
            
            # 从 metadata.yaml 读取依赖声明
            yaml_data = getattr(metadata, 'yaml', {}) or {}
            if 'depends' in yaml_data:
                for dep in yaml_data['depends']:
                    if isinstance(dep, dict):
                        dep_skill = dep.get('skill', '')
                        ver_const = dep.get('version', '*')
                        required = dep.get('required', True)
                        if dep_skill:
                            node.dependencies.append(SkillDependency(
                                skill_name=dep_skill,
                                version_constraint=ver_const,
                                required=required
                            ))
                    elif isinstance(dep, str):
                        node.dependencies.append(SkillDependency(skill_name=dep))
            
            self.nodes[skill_name] = node
        
        # 构建反向依赖（dependents）
        for node in self.nodes.values():
            for dep in node.dependencies:
                if dep.skill_name in self.nodes:
                    self.nodes[dep.skill_name].dependents.append(node.skill_name)
        
        return True
    
    def check_version(self, version: str, constraint: str) -> bool:
        """简化版本检查：仅支持 * 和 >=x.y.z"""
        if constraint == "*":
            return True
        match = re.match(r'>=\s*(\d+\.\d+\.\d+)', constraint)
        if match:
            min_version = match.group(1)
            return version >= min_version
        return True  # 其他约束暂不实现
    
    def analyze(self) -> Dict:
        """分析依赖图，返回报告"""
        analysis = {
            'total_skills': len(self.nodes),
            'total_dependencies': sum(len(n.dependencies) for n in self.nodes.values()),
            'nodes': {},
            'missing': [],
            'conflicts': [],
            'cycles': []
        }
        
        # 检查每个节点
        for name, node in self.nodes.items():
            analysis['nodes'][name] = {
                'version': node.version,
                'dependencies': [
                    {'skill': d.skill_name, 'version': d.version_constraint, 'required': d.required}
                    for d in node.dependencies
                ],
                'dependents': node.dependents
            }
            
            # 检查依赖是否存在
            for dep in node.dependencies:
                if dep.skill_name not in self.nodes:
                    analysis['missing'].append({
                        'skill': name,
                        'missing_dependency': dep.skill_name,
                        'required': dep.required
                    })
            
            # 检查版本冲突（简化：只检查直接冲突）
            for dep in node.dependencies:
                if dep.skill_name in self.nodes:
                    dep_node = self.nodes[dep.skill_name]
                    if not self.check_version(dep_node.version, dep.version_constraint):
                        analysis['conflicts'].append({
                            'skill': name,
                            'dependency': dep.skill_name,
                            'required': dep.version_constraint,
                            'actual': dep_node.version
                        })
        
        # 检测循环依赖 (DFS)
        visited = set()
        stack = []
        
        def dfs(node_name: str, path: List[str]):
            if node_name in stack:
                cycle = path[path.index(node_name):] + [node_name]
                analysis['cycles'].append(cycle)
                return
            if node_name in visited:
                return
            
            visited.add(node_name)
            stack.append(node_name)
            node = self.nodes.get(node_name)
            if node:
                for dep in node.dependencies:
                    if dep.skill_name in self.nodes:
                        dfs(dep.skill_name, path.copy())
            stack.pop()
        
        for name in self.nodes:
            dfs(name, [])
        
        return analysis
    
    def topological_sort(self) -> List[str]:
        """拓扑排序（加载顺序）"""
        # 简化的 Kahn 算法
        in_degree = {name: 0 for name in self.nodes}
        for node in self.nodes.values():
            for dep in node.dependencies:
                if dep.skill_name in in_degree:
                    in_degree[dep.skill_name] += 1
        
        queue = [name for name, deg in in_degree.items() if deg == 0]
        order = []
        
        while queue:
            current = queue.pop(0)
            order.append(current)
            for dep_name in self.nodes[current].dependents:
                if dep_name in in_degree:
                    in_degree[dep_name] -= 1
                    if in_degree[dep_name] == 0:
                        queue.append(dep_name)
        
        # 如果有环，将剩余节点追加
        if len(order) < len(self.nodes):
            remaining = [n for n in self.nodes if n not in order]
            order.extend(remaining)
        
        return order


# 全局管理器单例
_manager_instance = None


def get_dependency_manager() -> Optional[DependencyManager]:
    """获取全局依赖管理器实例"""
    global _manager_instance
    if _manager_instance:
        return _manager_instance
    
    # 尝试从 registry 构建
    try:
        from clawx_integration import EnhancedSuXiao
        # 注意：这里不能直接实例化，需要在 agent 初始化后调用
        # 暂时返回 None
        return None
    except:
        return None


def set_dependency_manager(manager: DependencyManager):
    """设置全局依赖管理器"""
    global _manager_instance
    _manager_instance = manager


# 命令行处理器
def skill_deps_command(args: dict = None, context=None):
    """显示技能依赖图"""
    import sys
    sys.path.insert(0, '.')
    from clawx_integration import EnhancedSuXiao
    
    # 获取当前 agent 实例（通过 manager）
    manager = get_dependency_manager()
    if not manager:
        # 尝试从 context 或全局获取
        return {"error": "依赖管理器未初始化"}
    
    analysis = manager.analyze()
    
    lines = ["📊 技能依赖分析", ""]
    
    # 显示总览
    lines.append(f"📦 技能总数: {analysis['total_skills']}")
    lines.append(f"🔗 依赖总数: {analysis['total_dependencies']}")
    lines.append(f"⚠️  缺失依赖: {len(analysis['missing'])}")
    lines.append(f"⚠️  版本冲突: {len(analysis['conflicts'])}")
    lines.append(f"🔄 循环依赖: {len(analysis['cycles'])}")
    lines.append("")
    
    if analysis['missing']:
        lines.append("❌ 缺失依赖:")
        for item in analysis['missing'][:10]:
            lines.append(f"  - {item['skill']} 依赖 {item['missing_dependency']} (required={item['required']})")
        lines.append("")
    
    if analysis['conflicts']:
        lines.append("⚠️  版本冲突:")
        for item in analysis['conflicts'][:10]:
            lines.append(f"  - {item['skill']} 需要 {item['dependency']} {item['required']}, 实际 {item['actual']}")
        lines.append("")
    
    if analysis['cycles']:
        lines.append("🔄 循环依赖:")
        for cycle in analysis['cycles'][:5]:
            lines.append(f"  {' -> '.join(cycle)}")
        lines.append("")
    
    # 显示拓扑排序
    order = manager.topological_sort()
    lines.append("📋 推荐加载顺序（拓扑排序）:")
    for i, skill in enumerate(order[:20], 1):
        lines.append(f"  {i}. {skill}")
    if len(order) > 20:
        lines.append(f"  ... 还有 {len(order) - 20} 个技能")
    
    return {
        "success": True,
        "output": "\n".join(lines),
        "analysis": analysis
    }


def skill_check_command(args: dict = None, context=None):
    """验证所有技能依赖完整性"""
    import sys
    sys.path.insert(0, '.')
    from clawx_integration import EnhancedSuXiao
    
    manager = get_dependency_manager()
    if not manager:
        return {"error": "依赖管理器未初始化"}
    
    analysis = manager.analyze()
    
    lines = ["🔍 依赖检查报告", ""]
    
    if not analysis['missing'] and not analysis['conflicts'] and not analysis['cycles']:
        lines.append("✅ 所有技能依赖完整且一致")
    else:
        lines.append(f"❌ 发现 {len(analysis['missing'])} 个缺失依赖")
        lines.append(f"❌ 发现 {len(analysis['conflicts'])} 个版本冲突")
        lines.append(f"❌ 发现 {len(analysis['cycles'])} 个循环依赖")
        lines.append("")
        
        if analysis['missing']:
            lines.append("建议安装缺失技能:")
            for item in analysis['missing'][:5]:
                lines.append(f"  /skill_install {item['missing_dependency']}")
            lines.append("")
        
        if analysis['conflicts']:
            lines.append("建议解决版本冲突:")
            for item in analysis['conflicts'][:5]:
                lines.append(f"  - {item['skill']}: 升级 {item['dependency']} 到 {item['required']}")
            lines.append("")
        
        if analysis['cycles']:
            lines.append("建议解除循环依赖:")
            for cycle in analysis['cycles'][:3]:
                lines.append(f"  - 移除: {' -> '.join(cycle)} 中的一条边")
            lines.append("")
    
    lines.append(f"📦 技能数: {analysis['total_skills']}")
    lines.append(f"🔗 依赖总数: {analysis['total_dependencies']}")
    
    return {
        "success": len(analysis['missing']) == 0 and len(analysis['conflicts']) == 0 and len(analysis['cycles']) == 0,
        "output": "\n".join(lines),
        "analysis": analysis
    }
