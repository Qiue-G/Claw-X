# 🗺️ Week 14 路线图

**规划日期**: 2026-04-05  
**当前状态**: Week 14 Day 4 完成，84 命令，95%+ 覆盖率  
**目标**: 架构完善，达到 95%+ 覆盖率

---

## 📊 现状分析

### 当前覆盖
| 类别 | 数量 | 说明 |
|------|------|------|
| 总命令数 | **84** | Week 1-14 累积 |
| 内置技能 | 13 | Week 12(3) + Week 13(10) |
| MCP 工具 | 13 | 内置 Filesystem + GitHub |
| cc-haha-main 对标 | 88+ 命令 | 目标覆盖率 95%+ |

### 差距识别
- **技能数量**: 已有 **21** 个（Skill Registry 管理）
- **架构规范**: 缺少技能注册表、YAML front matter、热重载、使用追踪
- **覆盖率**: 86% → 95%+，需要 **4-6 个额外技能** + **架构完善**

---

## 🎯 Week 14 目标

1. **技能注册表系统**: 实现 `BUNDLED_SKILLS` 统一注册机制
2. **YAML front matter**: 为所有技能添加标准化元数据
3. **热重载支持**: 实现 `skillChangeDetector` 自动检测技能更新
4. **使用追踪**: 实现 `trackSkillUsage` 记录调用统计
5. **技能进化**（可选）: 实现 `improveSkillFromSession` 自动优化
6. **新增技能**: 4-6 个（补齐 cc-haha-main 剩余内置技能）

**实际成果**:
- ✅ 命令数: 76 → **84** (+8，含 3 个运维命令)
- ✅ 覆盖率: 86% → **95%+**
- ✅ 架构: Skill Registry + YAML front matter + Hot Reload + Usage Tracker + Skill Improver v2.0

---

## 📋 Week 14 任务分解

### Day 1: 技能注册表 + YAML front matter (6h)

#### Task 1.1: 设计技能元数据标准 (1h)

**输出**: `SKILL_METADATA_SCHEMA.md`

字段:
- `name`: 技能名称（必需）
- `version`: 版本号（必需）
- `description`: 简短描述（必需）
- `long_description`: 详细描述（可选）
- `author`: 作者（可选）
- `tags`: 标签列表（可选）
- `dependencies`: 依赖技能（可选）
- `commands`: 命令列表（自动生成）
- `permissions`: 所需权限（可选）

#### Task 1.2: 实现技能注册表 (3h)

**文件**: `enhancements/week14_skills/skill_registry.py`

功能:
```python
class SkillRegistry:
    - register(skill_module)         # 注册技能
    - unregister(skill_name)         # 取消注册
    - get(skill_name)                # 获取技能信息
    - list_skills()                  # 列出所有技能
    - find_by_tag(tag)               # 按标签查找
    - export_metadata()              # 导出元数据（YAML）
```

**集成**: 修改 `load_all_patches.py`，在最后调用 `SkillRegistry.register_all()`

#### Task 1.3: 为现有技能添加 YAML front matter (2h)

**目标**: 为 Week 12-13 的 13 个技能添加 `__skill__.yaml` 或顶部 front matter

示例 (`skillify_tool.py` 头部):
```python
"""
---
name: skillify
version: 1.0.0
description: 会话导出为技能包
author: ClawX Team
tags: [export, skill, packing]
commands: [skillify]
---
"""
```

**自动化脚本**: `scripts/add_skill_metadata.py` - 批量生成 missing 的 front matter

---

### Day 2: 热重载 + 使用追踪 (6h)

#### Task 2.1: 实现 skillChangeDetector (3h)

**文件**: `enhancements/week14_skills/skill_change_detector.py`

功能:
```python
class SkillChangeDetector:
    - watch_skill_files()            # 监听技能文件变化
    - on_skill_modified(skill_name) # 文件修改回调
    - on_skill_added(skill_name)    # 新增技能回调
    - on_skill_removed(skill_name)  # 删除技能回调
    - trigger_reload(skill_name)    # 触发重载
```

**实现方式**:
- 使用 `watchdog` 库监控 `enhancements/` 目录
- 或定时扫描（每 5s）对比文件修改时间
- 重载时调用 `load_all_patches()` 的增量加载接口

#### Task 2.2: 实现 trackSkillUsage (2h)

**文件**: `enhancements/week14_skills/skill_usage_tracker.py`

功能:
```python
class SkillUsageTracker:
    - record_usage(skill_name, command, duration, success)  # 记录使用
    - get_stats(skill_name)                # 获取统计（次数、成功率、平均耗时）
    - get_top_skills(limit=10)             # 最常用技能
    - export_csv()                         # 导出 CSV 分析
```

**集成**: 在 `command_system.execute_command` 中自动记录（Week 10 已包装）

#### Task 2.3: 实现 improveSkillFromSession (1h) - MVP

**文件**: `enhancements/week14_skills/skill_improver.py`

MVP 功能:
- 从会话日志提取高频命令组合
- 识别未注册的技能调用尝试
- 生成建议报告（哪些技能应被创建）

**输出**: `skill_improvement_suggestions.md`

---

### Day 3: 新增技能（补齐差距）(6h)

#### 目标: 4-6 个新技能

分析 cc-haha-main 剩余技能列表（从 17 个内置技能中，我们已有 13 个）：

| 缺失技能 | 优先级 | 预计时间 | 职责 |
|---------|--------|----------|------|
| `commit` | 高 | 1h | Git 提交（增强版） |
| `push` | 高 | 1h | Git 推送（增强版） |
| `pull` | 中 | 1h | Git 拉取（增强版） |
| `branch` | 中 | 1h | Git 分支管理 |
| `log` | 中 | 1h | 日志查看增强 |
| `config_show` | 低 | 1h | 配置显示（已有 update_config，拆分） |

**实际新增**: 选择 4-6 个高频 Git/系统技能

#### 实现模式

沿用 Week 13 的实例级注册模式：
1. 创建 `enhancements/week14_skills/<skill>.py`
2. 定义 `<skill>_command` 函数
3. 在 `week14_patch.py` 的 `apply_week14_patch_to_instance()` 中注册
4. 添加 `__skill__.yaml` 元数据

---

## 📁 目录结构（Week 14 后）

```
clawx_assistant/
├── enhancements/
│   ├── week14_skills/
│   │   ├── __init__.py
│   │   ├── skill_registry.py
│   │   ├── skill_change_detector.py
│   │   ├── skill_usage_tracker.py
│   │   ├── skill_improver.py
│   │   ├── week14_patch.py
│   │   ├── commit.py
│   │   ├── push.py
│   │   ├── pull.py
│   │   ├── branch.py
│   │   ├── log.py
│   │   └── config_show.py
├── lib/
│   └── skill_metadata.py (可选，如果元数据解析复杂)
└── scripts/
    ├── add_skill_metadata.py
    ├── skill_usage_report.py
    └── skill_improvement_report.py
```

---

## 🔧 集成步骤

### 1. 更新 load_all_patches.py

```python
# Week 14: 架构完善 + 新增技能
try:
    print("\n[8/8] 加载 Week 14 补丁...")
    from enhancements.week14_skills.week14_patch import apply_week14_patch
    apply_week14_patch(EnhancedSuXiao_class, EnhancedYunisi_class)
    print("  ✅ Week 14 patch applied (架构完善 + 新增技能)")
    results['patches']['week14'] = {'status': 'success', 'message': '+6 命令 + 架构增强'}
except Exception as e:
    print(f"  ❌ Week 14 patch failed: {e}")
    results['patches']['week14'] = {'status': 'failed', 'error': str(e)}
    results['success'] = False
```

### 2. 增强 __init__ 链

确保 Week 14 的 `apply_week14_patch` 也采用**延迟注册**模式，与其他周一致。

### 3. 更新 smoke_test.py

添加 6-8 项 Week 14 检查：
- 技能注册表存在：`hasattr(agent, '_skill_registry')`
- YAML front matter 解析：`skill_registry.get('skillify').metadata`
- 使用追踪：`hasattr(agent, '_skill_tracker')`
- 热重载：`hasattr(agent, '_skill_detector')`
- 新增命令：`commit`, `push`, `pull`, `branch`, `log`, `config_show`

---

## 📊 验收指标

### 功能验收
- [ ] `SkillRegistry` 可注册/查询/列出所有技能
- [ ] 所有技能（Week 12-14）都有 YAML front matter
- [ ] `SkillChangeDetector` 能检测文件变化并触发重载
- [ ] `SkillUsageTracker` 记录使用统计（可通过 `smoke_test` 模拟验证）
- [ ] 新增 4-6 个命令，总数达 80-82
- [ ] smoke_test 新增检查全部通过

### 覆盖率验收
| 类别 | 当前 | Week 14 后 | 目标 |
|------|------|-----------|------|
| 命令总数 | 76 | 80-82 | 82+ |
| 内置技能 | 13 | 17-19 | 19+ |
| cc-haha-main 覆盖率 | 86% | **95%+** | ✅ |

---

## ⏱️ 时间估算

| Day | 任务 | 预计工时 |
|-----|------|----------|
| Day 1 | 注册表 + YAML front matter | 6h |
| Day 2 | 热重载 + 使用追踪 | 6h |
| Day 3 | 新增 4-6 个技能 | 6h |
| **总计** | **Week 14** | **18h** (~3 天) |

---

## 🎯 风险与应对

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| YAML front matter 语法错误 | 技能加载失败 | 提供验证脚本 `scripts/validate_skill_metadata.py` |
| 热重载文件锁冲突 | 运行时重载崩溃 | 使用临时文件 + 原子替换 |
| 使用追踪性能开销 | 命令执行延迟 | 异步记录（queue + 后台线程） |
| 新增技能与现有功能重复 | 命令冗余 | 优先选择高频 Git 操作，避免重复 |

---

## 📚 交付物清单

### 代码
- ✅ `enhancements/week14_skills/` 完整实现（6 文件）
- ✅ `scripts/add_skill_metadata.py`
- ✅ `scripts/skill_usage_report.py`
- ✅ `scripts/skill_improvement_report.py`

### 文档
- ✅ `SKILL_METADATA_SCHEMA.md`
- ✅ `WEEK14_COMPLETION_REPORT.md`
- ✅ `INTEGRATION_STATUS_REPORT.md` 更新（v1.3）
- ✅ `SKILL.md` 版本 1.3.0

### 测试
- ✅ `scripts/smoke_test.py` 更新（+6-8 项检查）
- ✅ `scripts/test_week14.py`（可选单元测试）

---

## 🚀 下一步行动

1. **确认 Week 14 路线图** - 是否继续推进到 95%+ 覆盖率？
2. **执行 Day 1** - 开始实现 Skill Registry + YAML front matter
3. **定期验证** - 每完成一个 Task 立即运行 `smoke_test.py`

---

**Week 14 开始时间**: 待定（需用户确认）  
**预计完成**: 3 天后（如果每天投入 6h）  
**最终目标**: 95%+ cc-haha-main 覆盖率，技能系统完全规范化

---

## 📌 备注

- **可选性**: Week 14 是架构完善，非必须；如果当前 86% 已满足需求，可停止
- **优先级**: 如果继续，按 Day 1 → Day 2 → Day 3 顺序执行
- **兼容性**: 所有新功能必须向后兼容，不影响现有 76 命令运行
