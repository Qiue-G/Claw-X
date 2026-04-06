# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
ClawX AI Assistant - v1.7.0 (Week 17: Core Decoupling)
L1/L2 Entry Point and Orchestration.
"""

import os
import sys
import time
import asyncio
from typing import Dict, List, Optional, Any

# Ensure core is in path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Import Core Decoupled Components (L3, L4, L5)
from core.context import ContextManager
from core.command_aggregator import CommandAggregator
from core.query_engine import QueryEngine
from core.profiler import SkillProfiler
from core.bridge import BridgeManager, ExecutionMode
from core.cache import CacheManager
from core.permission import PermissionManager
from load_all_patches import load_all_patches, init_patch_registry
import re

# Week 1 Core Commands (Legacy)
try:
    from enhancements.week1_optimizations import (
        bash_command_handler,
        git_status_handler,
        git_diff_handler,
        git_log_handler,
        search_code_handler,
        find_files_handler,
        read_files_handler
    )
    HAS_WEEK1 = True
except ImportError:
    HAS_WEEK1 = False

class EnhancedAgent:
    """Base class for enhanced agents (SuXiao & Yunisi)."""
    def __init__(self, name: str, command_system: CommandAggregator):
        self.name = name
        self.command_system = command_system

    def execute_command(self, cmd_name: str, **kwargs):
        return self.command_system.execute(cmd_name, **kwargs)

class EnhancedSuXiao(EnhancedAgent):
    """The analytical and code-focused agent."""
    def __init__(self, aggregator: CommandAggregator):
        super().__init__("苏晓 (SuXiao)", aggregator)

class EnhancedYunisi(EnhancedAgent):
    """The creative and UI/UX focused agent."""
    def __init__(self, aggregator: CommandAggregator):
        super().__init__("尤妮丝 (Yunisi)", aggregator)

class ClawXAssistant:
    """
    Main Orchestrator (L1/L2).
    Coordinates the Query Engine, Command Aggregator, and Context Manager.
    """
    def __init__(self, lazy: bool = False, mode: ExecutionMode = ExecutionMode.INTERACTIVE):
        print(f"🚀 Initializing ClawX Assistant (v1.9.0)...")
        
        # 1. Initialize Infrastructure (L3, L4, L5, L7)
        self.bridge = BridgeManager(mode=mode)
        self.profiler = SkillProfiler()
        self.context_manager = ContextManager()
        self.command_system = CommandAggregator()
        
        # 2. Initialize Patch Registry (class references only, no instances yet)
        self.patch_registry = init_patch_registry(EnhancedSuXiao, EnhancedYunisi, None, None)
        
        # 3. Load ALL patches FULL before agent instantiation
        #    This ensures patched __init__() registers commands when agents are created.
        print("📦 Loading all skill patches (full pre-load)...")
        self.patch_registry.load_all_sync()
        
        # 4. Initialize Agents (patched classes -> commands auto-registered)
        self.suxiao = EnhancedSuXiao(self.command_system)
        self.yunisi = EnhancedYunisi(self.command_system)
        
        # 4.1 Apply Week 20 Test System Commands (instance patch, since its commands are not in class __init__)
        try:
            from enhancements.week20_testing.week20_patch import apply_week20_patch_to_instance
            apply_week20_patch_to_instance(self.suxiao)
            apply_week20_patch_to_instance(self.yunisi)
        except Exception as e:
            print(f"⚠️  Week 20 instance patch failed: {e}")
        
        # 5. Register Week 1 Core Commands (Built-in)
        self._register_week1_commands()
        
        # 6. Register System Commands
        self._register_system_commands()
        
        # 7. Initialize Query Engine (L5)
        self.query_engine = QueryEngine(profiler=self.profiler)
        
        # 8. Set global reference for cross-module access
        import clawx_integration
        clawx_integration._current_assistant = self
        
        print(f"✅ ClawX Assistant Ready. Total commands in Aggregator: {len(self.command_system.commands)}")

    def _register_week1_commands(self):
        if HAS_WEEK1:
            for name, cmd in [
                ('bash_command_handler', bash_command_handler),
                ('git_status_handler', git_status_handler),
                ('git_diff_handler', git_diff_handler),
                ('git_log_handler', git_log_handler),
                ('search_code_handler', search_code_handler),
                ('find_files_handler', find_files_handler),
                ('read_files_handler', read_files_handler)
            ]:
                self.command_system.register_command(name, cmd, metadata={'level': 1, 'intent': 'technical'})

    def _register_lazy_stubs(self):
        """Scan directories and register stubs that trigger lazy loading."""
        count = 0
        enh_dir = os.path.join(BASE_DIR, 'enhancements')
        
        # Simple mapping of directory names to week numbers
        for folder in os.listdir(enh_dir):
            if folder.startswith('week') and ('_enhancements' in folder or '_skills' in folder):
                try:
                    week_num = int(re.search(r'week(\d+)', folder).group(1))
                    folder_path = os.path.join(enh_dir, folder)
                    
                    # Scan .py files in the folder (excluding __init__.py and patch files)
                    for file in os.listdir(folder_path):
                        if file.endswith('.py') and not file.startswith('__') and '_patch' not in file:
                            cmd_name = file[:-3] # Remove .py
                            
                            # Create a stub that loads the week and then executes
                            def make_stub(w_num, c_name):
                                def stub_handler(*args, **kwargs):
                                    self.patch_registry.load_week(w_num)
                                    # After loading, the command should be in the aggregator
                                    # because most patches call instance.command_system.register_command()
                                    if c_name in self.command_system.commands:
                                        real_handler = self.command_system.commands[c_name]
                                        # If it's still the stub, we have a circular reference or load failure
                                        if real_handler == stub_handler:
                                            # Try finding it on agents as fallback
                                            real_handler = getattr(self.suxiao, c_name, None) or getattr(self.yunisi, c_name, None)
                                        
                                        if real_handler and real_handler != stub_handler:
                                            # Update aggregator for future calls
                                            self.command_system.commands[c_name] = real_handler
                                            return self.command_system.execute(c_name, *args, **kwargs)
                                    
                                    raise AttributeError(f"Command {c_name} not found in Aggregator after loading Week {w_num}")
                                return stub_handler
                            
                            self.command_system.register_command(cmd_name, make_stub(week_num, cmd_name), 
                                                              metadata={'week': week_num, 'is_lazy': True})
                            count += 1
                except Exception:
                    continue
        print(f"📊 Registered {count} lazy command stubs.")

    def _register_system_commands(self):
        """Register core system commands."""
        def profiler_report_handler(args, context=None):
            stats = self.profiler.get_all_skill_stats()
            if not stats: return "No profiling data available yet."
            
            report = ["**ClawX Skill Performance Report**"]
            report.append(f"{'Skill Name':<30} | {'Avg(s)':<8} | {'Success':<8} | {'Count':<6}")
            report.append("-" * 65)
            
            for sname, sdata in sorted(stats.items(), key=lambda x: x[1]['avg_duration'], reverse=True):
                report.append(f"{sname:<30} | {sdata['avg_duration']:<8.3f} | {sdata['success_rate']:<8.1%} | {sdata['total_executions']:<6}")
            
            return "\n".join(report)

        self.command_system.register_command('profiler_report', profiler_report_handler, metadata={'intent': 'system'})

    def _register_discovered_commands(self):
        """Automatically discover monkey-patched methods that weren't explicitly registered."""
        count = 0
        # Discover from SuXiao (Analytical)
        for attr_name in dir(self.suxiao):
            if not attr_name.startswith('_'):
                attr = getattr(self.suxiao, attr_name)
                if callable(attr) and not hasattr(EnhancedAgent, attr_name) and attr_name not in self.command_system.commands:
                    self.command_system.register_command(attr_name, attr, metadata={'agent': 'suxiao', 'intent': 'technical'})
                    count += 1
        
        # Discover from Yunisi (Creative)
        for attr_name in dir(self.yunisi):
            if not attr_name.startswith('_'):
                attr = getattr(self.yunisi, attr_name)
                if callable(attr) and not hasattr(EnhancedAgent, attr_name) and attr_name not in self.command_system.commands:
                    self.command_system.register_command(attr_name, attr, metadata={'agent': 'yunisi', 'intent': 'creative'})
                    count += 1
        print(f"📊 Registered {count} additional monkey-patched methods to Aggregator.")

    def chat(self, query: str, session_id: str = "default_user", context: Optional[Dict] = None):
        """
        Main chat entry point.
        
        Week 21 Day 2 新增:
        - 支持 context 参数（包含 confirmed 等字段）
        - CLI 通过 --yes/--confirmed 传入 context.confirmed=True
        
        Args:
            query: 用户查询
            session_id: 会话 ID
            context: 可选的上下文字典（如 {'confirmed': True}）
        
        Returns:
            str: Plain text response
        """
        # Get optimized context (L4)
        base_context = self.context_manager.get_optimized_context(session_id, query)
        
        # Week 21 Day 2: 合并外部传入的 context（优先级更高）
        if context and isinstance(context, dict):
            base_context.update(context)
        
        # Process query through Query Engine (L5)
        response = self.query_engine.process_query(
            query, 
            session_id, 
            base_context, 
            self.command_system
        )
        
        # Update session history (L4)
        session = self.context_manager.get_session(session_id)
        session.add_message("user", query)
        session.add_message("assistant", response)
        
        self.context_manager.save_sessions()
        
        return response

# Legacy/Compatibility Layer
if __name__ == "__main__":
    assistant = ClawXAssistant()
    print("\n--- Test Mode ---")
    
    # 1. First run to generate some profiling data
    q1 = "Show me git status"
    print(f"User: {q1}")
    res1 = assistant.chat(q1)
    print(f"Assistant: {res1}")
    
    # 2. Run system command to see report
    q2 = "Show system performance report"
    print(f"\nUser: {q2}")
    res2 = assistant.chat(q2)
    print(f"Assistant:\n{res2}")
