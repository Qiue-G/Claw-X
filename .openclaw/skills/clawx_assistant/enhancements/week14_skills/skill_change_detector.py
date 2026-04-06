"""---
name: skill_change_detector
version: "1.0.0"
description: 技能热重载检测器（文件监视 + 自动重载）
author: ClawX Team
tags: ['hot-reload', 'dev', 'monitor']
commands: ["skill_reload"]
---"""

"""
技能热重载检测器

职责:
- 监控 enhancements/week*_skills/ 目录中所有技能文件
- 检测文件修改时间变化
- 触发热重载（重新加载技能模块 + 重新注册命令）
- 支持手动重载单个技能或全部

注意：由于命令注册必须在 __init__ 后调用 command_system.register_command，
热重载只应用于开发环境或作为运行时更新机制。
"""

import sys
import os
import importlib
from pathlib import Path
from typing import Dict, Set, Optional, Callable
from datetime import datetime
import hashlib

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
    print("[SkillChangeDetector] ✅ watchdog 已安装，自动监视功能可用")
except ImportError:
    WATCHDOG_AVAILABLE = False
    print("[SkillChangeDetector] ⚠️  警告：watchdog 未安装，将使用基于时间戳的手动检测")
    print("[SkillChangeDetector] 💡 提示：如需自动监视功能，请运行：pip install watchdog")
    print("[SkillChangeDetector] 📝 当前可使用 /skill_reload 命令手动重载技能")


class SkillChangeDetector:
    """
    技能文件变化监视器
    
    使用模式:
    - 自动: 启动 observer 线程监视文件系统（需要 watchdog）
    - 手动: 调用 check_and_reload() 手动检查
    
    重载策略:
    1. 检测到文件修改时间变化
    2. 重新导入模块（importlib.reload）
    3. 重新调用对应 weekX_patch 的注册函数
    """
    
    def __init__(self, agent_instance, watch_interval: int = 5):
        """
        初始化变化检测器
        
        Args:
            agent_instance: 主 agent 实例（用于命令注册）
            watch_interval: 手动检查间隔（秒）
        """
        self.agent = agent_instance
        self.watch_interval = watch_interval
        
        # 文件 -> 修改时间戳 + 哈希
        self.file_states: Dict[Path, dict] = {}
        
        # 已加载的模块缓存
        self.modules: Dict[str, any] = {}
        
        # 观察者线程（watchdog 自动模式）
        self.observer: Optional[Observer] = None
        self.auto_watch = False
        
        # 回调（重载后执行）
        self.on_reload_callback: Optional[Callable] = None
        
        # 初始化扫描
        self._scan_all_skills()
        
        print("[SkillChangeDetector] 已初始化（手动检查模式）")
    
    def _get_skill_dirs(self) -> list:
        """获取所有技能目录"""
        base_dir = Path(__file__).parent.parent  # clawx_assistant
        enhancements_dir = base_dir / 'enhancements'
        if not enhancements_dir.exists():
            return []
        return list(enhancements_dir.glob('week*_skills/'))
    
    def _scan_all_skills(self):
        """扫描所有技能文件并记录状态"""
        skill_dirs = self._get_skill_dirs()
        
        for skill_dir in skill_dirs:
            py_files = list(skill_dir.glob('*.py'))
            for py_file in py_files:
                if py_file.name.startswith('_') or py_file.name == '__init__.py':
                    continue
                # 所有 .py 文件都监控（包括 patch）
                self.file_states[py_file] = self._file_state(py_file)
        
        print(f"[SkillChangeDetector] 已扫描 {len(self.file_states)} 个文件")
    
    def _file_state(self, filepath: Path) -> dict:
        """获取文件的校验状态"""
        try:
            mtime = filepath.stat().st_mtime
            with open(filepath, 'rb') as f:
                content = f.read()
            checksum = hashlib.md5(content).hexdigest()[:8]
            return {'mtime': mtime, 'checksum': checksum}
        except Exception:
            return {'mtime': 0, 'checksum': ''}
    
    def check_for_changes(self) -> bool:
        """
        检查是否有文件变化
        
        Returns:
            True 如果有变化
        """
        changes = []
        for filepath, old_state in list(self.file_states.items()):
            if not filepath.exists():
                # 文件被删除
                changes.append(('deleted', filepath))
                del self.file_states[filepath]
                continue
            
            new_state = self._file_state(filepath)
            if (old_state['mtime'] != new_state['mtime'] or 
                old_state['checksum'] != new_state['checksum']):
                changes.append(('modified', filepath))
                self.file_states[filepath] = new_state
        
        return len(changes) > 0
    
    def reload_skill(self, filepath: Path) -> bool:
        """
        重载单个技能文件
        
        Args:
            filepath: 技能文件路径
            
        Returns:
            成功返回 True
        """
        filename = filepath.stem
        
        try:
            # 1. 如果是补丁文件，重新应用补丁
            if filename.endswith('_patch'):
                week_name = filepath.parent.name  # 如 week13_skills
                module_name = f"{week_name}.{filename}"
                
                if module_name in sys.modules:
                    importlib.reload(sys.modules[module_name])
                else:
                    __import__(module_name, fromlist=['*'])
                
                module = sys.modules.get(module_name)
                if module and hasattr(module, 'apply_weekX_patch'):
                    # 获取 patch 应用函数
                    apply_func = getattr(module, 'apply_weekX_patch')
                    
                    # 获取增强类
                    EnhancedSuXiao = type(self.agent)
                    EnhancedYunisi = None  # 简化：先只处理苏晓
                    
                    apply_func(EnhancedSuXiao, EnhancedYunisi)
                    
                    # 重新初始化 agent 以应用补丁
                    # 注意：这会清空所有状态！仅用于开发模式
                    print(f"[SkillChangeDetector] ⚠️  重载补丁 {filename} 需要重启 agent 才能完全生效")
                    return True
            
            # 2. 如果是普通命令文件，先找到对应的补丁模块重新注册
            # 简化：这里只标记需要重载，实际重载通过重新加载 weekX_patch 完成
            print(f"[SkillChangeDetector] 检测到 {filename} 变化，请重启 agent 或通过工作区命令重载")
            return True
            
        except Exception as e:
            print(f"[SkillChangeDetector] 重载 {filepath.name} 失败: {e}")
            return False
    
    def reload_all_changed(self) -> int:
        """
        重载所有已变化的文件
        
        Returns:
            重载的文件数量
        """
        changed_files = []
        for filepath in self.file_states.keys():
            current_state = self._file_state(filepath)
            old_state = self.file_states[filepath]
            
            if (old_state['mtime'] != current_state['mtime'] or 
                old_state['checksum'] != current_state['checksum']):
                changed_files.append(filepath)
                self.file_states[filepath] = current_state
        
        reloaded = 0
        for filepath in changed_files:
            if self.reload_skill(filepath):
                reloaded += 1
        
        if reloaded > 0:
            print(f"[SkillChangeDetector] 热重载完成：{reloaded} 个文件")
        return reloaded
    
    def start_auto_watch(self):
        """
        启动自动文件监视（需要 watchdog）
        
        注意：这会启动后台线程，在文件变化时自动触发回调
        """
        if not WATCHDOG_AVAILABLE:
            print("[SkillChangeDetector] 未安装 watchdog，无法启动自动监视")
            return False
        
        if self.auto_watch:
            return True
        
        # 实现 watchdog 事件处理器
        skill_dirs = [str(d) for d in self._get_skill_dirs()]
        
        class Handler(FileSystemEventHandler):
            def __init__(self, detector):
                self.detector = detector
            
            def on_modified(self, event):
                if event.is_directory:
                    return
                p = Path(event.src_path)
                if p.suffix == '.py' and p.exists():
                    print(f"\n[SkillChangeDetector] 📁 检测到文件变化: {p.name}")
                    self.detector.reload_all_changed()
                    if self.detector.on_reload_callback:
                        self.detector.on_reload_callback()
        
        self.event_handler = Handler(self)
        self.observer = Observer()
        for d in skill_dirs:
            self.observer.schedule(self.event_handler, d, recursive=False)
        self.observer.start()
        self.auto_watch = True
        
        print("[SkillChangeDetector] 🟢 自动监视已启动（watchdog）")
        return True
    
    def stop_auto_watch(self):
        """停止自动监视"""
        if self.observer and self.auto_watch:
            self.observer.stop()
            self.observer.join()
            self.auto_watch = False
            print("[SkillChangeDetector] 🔴 自动监视已停止")
    
    def set_reload_callback(self, callback: Callable):
        """设置重载后的回调函数"""
        self.on_reload_callback = callback
    
    def get_stats(self) -> dict:
        """获取检测器统计信息"""
        return {
            'auto_watch': self.auto_watch,
            'watchdog_available': WATCHDOG_AVAILABLE,
            'monitored_files': len(self.file_states),
            'watch_interval': self.watch_interval
        }


# 单例访问器
_global_detector: Optional[SkillChangeDetector] = None

def get_skill_change_detector(agent=None, start_watch: bool = False) -> Optional[SkillChangeDetector]:
    """
    获取全局 SkillChangeDetector 实例
    
    Args:
        agent: agent 实例（首次创建时传入）
        start_watch: 是否立即启动自动监视
        
    Returns:
        SkillChangeDetector 实例
    """
    global _global_detector
    if _global_detector is None:
        if agent is None:
            return None
        _global_detector = SkillChangeDetector(agent)
    
    if start_watch and not _global_detector.auto_watch:
        _global_detector.start_auto_watch()
    
    return _global_detector
