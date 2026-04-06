# -*- coding: utf-8 -*-
"""
Unified Patch Loader (v2.0 - Week 18: Lazy Loading)
Supports on-demand loading of skill patches to minimize startup time.
"""

import sys
import os
import importlib
from typing import Type, Any, Dict, Callable, Optional

# Setup base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

LIB_DIR = os.path.join(BASE_DIR, 'lib')
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)

class PatchRegistry:
    """Manages the registration and execution of lazy-loaded patches."""
    def __init__(self, suxiao_cls: Type[Any], yunisi_cls: Type[Any], suxiao_inst: Any = None, yunisi_inst: Any = None):
        self.suxiao_cls = suxiao_cls
        self.yunisi_cls = yunisi_cls
        self.suxiao_inst = suxiao_inst
        self.yunisi_inst = yunisi_inst
        self.loaded_weeks = set()
        self.patch_map: Dict[int, str] = {
            5: "enhancements.week5_enhancements.week5_patch",
            6: "enhancements.week6_enhancements.week6_patch",
            7: "enhancements.week7_enhancements.week7_patch",
            9: "enhancements.week9_enhancements.week9_patch",
            10: "enhancements.week10_enhancements.week10_patch",
            12: "enhancements.week12_skills.week12_patch",
            13: "enhancements.week13_skills.week13_patch",
            14: "enhancements.week14_skills.week14_patch",
            15: "enhancements.week15_skills.week15_patch",
            16: "enhancements.week16_skills.week16_patch",
            20: "enhancements.week20_testing.week20_patch",
        }

    def load_week(self, week_num: int) -> bool:
        """Dynamically import and apply a specific week's patch."""
        if week_num in self.loaded_weeks:
            return True
        
        if week_num not in self.patch_map:
            return False
            
        module_path = self.patch_map[week_num]
        try:
            print(f"📦 [LazyLoad] Loading Week {week_num} patch...")
            module = importlib.import_module(module_path)
            
            # 1. Apply to Classes (Standard)
            func_name = f"apply_week{week_num}_patch"
            if hasattr(module, func_name):
                patch_func = getattr(module, func_name)
                patch_func(self.suxiao_cls, self.yunisi_cls)
            
            # 2. Apply to existing Instances (Crucial for Week 13+)
            inst_func_name = f"apply_week{week_num}_patch_to_instance"
            if hasattr(module, inst_func_name):
                inst_patch_func = getattr(module, inst_func_name)
                if self.suxiao_inst: inst_patch_func(self.suxiao_inst)
                if self.yunisi_inst: inst_patch_func(self.yunisi_inst)
            
            self.loaded_weeks.add(week_num)
            print(f"  ✅ Week {week_num} patch applied.")
            return True
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"  ❌ Failed to load Week {week_num}: {e}")
            return False

    def load_all_sync(self):
        """Compatibility method for legacy full-load mode."""
        for week in sorted(self.patch_map.keys()):
            self.load_week(week)

def init_patch_registry(suxiao_cls: Type[Any], yunisi_cls: Type[Any], suxiao_inst: Any = None, yunisi_inst: Any = None) -> PatchRegistry:
    """Initialize the registry without performing the actual loading."""
    return PatchRegistry(suxiao_cls, yunisi_cls, suxiao_inst, yunisi_inst)

# Maintain legacy entry point for compatibility during refactoring
def load_all_patches(EnhancedSuXiao_class: Type[Any], EnhancedYunisi_class: Type[Any]) -> dict:
    registry = init_patch_registry(EnhancedSuXiao_class, EnhancedYunisi_class)
    registry.load_all_sync()
    return {'success': True, 'registry': registry}
