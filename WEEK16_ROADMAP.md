# Week 16 路线图：架构优化与技能生态

**计划时间**: 2026-04-05 (Week 16 Day 1)  
**预期完成**: 2026-04-07 (3 天)  
**当前状态**: Week 15 已完成（91 命令，98-100% 覆盖率）

---

## 🎯 Week 16 总体目标

在完成核心命令对标后，转向**架构优化**，构建更健壮、可测试、可扩展的技能系统。

### 核心主题

1. **技能依赖管理** - 声明式依赖、自动加载、循环检测
2. **技能组合系统** - Pipeline 定义、参数传递、错误回滚
3. **技能测试框架** - 单元测试生成、集成测试、Mock 支持
4. **技能市场（MVP）** - 远程技能发现与安装

---

## 📊 成功标准

| 指标 | 目标 |
|------|------|
| 新增技能数 | 4 个（依赖管理、组合、测试、市场） |
| 总命令数 | 91 → 95+ |
| 测试覆盖率 | 核心技能 100% |
| 文档完整度 | 100% |
| 向后兼容 | 100% |

---

## 🗓️ 实施计划（3 天）

### Day 1: 技能依赖管理（Skill Dependency Manager）

**目标**: 实现技能依赖声明与自动加载

**新增组件**:
- `enhancements/week16_skills/skill_dependencies.py`
  - `SkillDependency` 类（依赖描述）
  - `DependencyManager` 类（加载、检测、版本检查）

**命令**:
- `/skill_deps` - 查看技能依赖图
- `/skill_check` - 验证依赖完整性

**依赖规格**:
```yaml
# 技能 YAML front matter 扩展
depends:
  - skill: disk_usage
    version: ">=1.0.0"
  - skill: network_diag
    version: "*"
conflicts:
  - skill: obsolete_tool
```

**功能**:
- 依赖拓扑排序
- 循环依赖检测
- 版本约束检查（SemVer）
- 缺失依赖提示

**预期影响**:
- 命令数: +2 → 93

---

### Day 2: 技能组合系统（Skill Composition）

**目标**: 允许多个技能组合为新技能或 Pipeline

**新增组件**:
- `enhancements/week16_skills/skill_composer.py`
  - `SkillComposer` 类
  - `Pipeline` 类（步骤、条件、错误处理）

**命令**:
- `/compose` - 创建组合技能
- `/pipeline` - 执行预定义流水线

**组合语法**:
```bash
/compose deploy = git_merge + docker_build + kubectl_apply
/pipeline ci --branch main
```

**功能**:
- 线性执行、并行分支
- 参数透传与映射
- 条件跳过（基于前面步骤结果）
- 错误回滚（rollback 步骤）

**预期影响**:
- 命令数: +2 → 95

---

### Day 3: 技能测试框架（Skill Testing Framework）

**目标**: 为技能提供自动化测试能力

**新增组件**:
- `enhancements/week16_skills/skill_tester.py`
  - `SkillTester` 类
  - `TestSuite` 类
  - `MockContext` 类

**命令**:
- `/skill_test` - 运行技能测试
- `/skill_-coverage` - 生成覆盖率报告

**测试定义** (YAML):
```yaml
# tests/disk_analyze_test.yaml
skill: disk_analyze
tests:
  - name: "分析小目录"
    args:
      command: "--top 5 --path /tmp"
    expect:
      success: true
      output_contains: "目录大小排行"
  - name: "缺失路径参数"
    args:
      command: "--top 5"
    expect:
      success: false
      error_contains: "必须指定 --path"
```

**功能**:
- 自动从 `tests/` 目录加载
- 断言支持：output_contains, output_matches, success, error_contains
- Mock 外部依赖（subprocess、网络）
- HTML/JSON 报告生成

**预期影响**:
- 命令数: +1 → 96
- 覆盖率提升至 95%+

---

## 🏗️ 架构设计原则

### 1. 非侵入式

所有新组件通过 `week16_patch.py` 延迟注册，保持与现有系统兼容。

### 2. 兼容性

- Skill Registry 自动发现
- YAML front matter 标准
- 不破坏现有技能

### 3. 最小依赖

- 不引入外部库（除标准库）
- 使用已有 MCP/记忆组件

### 4. 渐进增强

- Day 1 独立完成即可用
- Day 2、3 可以并行开发
- 任何一天失败不影响整体交付

---

## 📐 详细规格（Day 1 - 依赖管理）

### 类设计

```python
class SkillDependency:
    """单个依赖描述"""
    skill_name: str
    version_constraint: str  # ">=1.0.0", "*"
    required: bool = True

class DependencyNode:
    """技能依赖图节点"""
    skill_name: str
    dependencies: List[SkillDependency]
    dependents: List[str]  # 反向引用
    version: str

class DependencyManager:
    """依赖管理器"""
    
    def __init__(self, registry: SkillRegistry):
        self.registry = registry
        self.graph: Dict[str, DependencyNode] = {}
    
    def load_from_yaml(self, skill_name: str, yaml_data: dict):
        """从技能 YAML 加载依赖声明"""
        pass
    
    def analyze(self) -> DependencyGraph:
        """分析完整依赖图"""
        pass
    
    def check(self) -> List[DependencyIssue]:
        """检查依赖问题（缺失、冲突、循环）"""
        pass
    
    def topological_sort(self) -> List[str]:
        """拓扑排序（加载顺序）"""
        pass
```

### 命令实现

#### `/skill_deps [<skill_name>]`

**功能**: 显示技能依赖图

**输出**:
```
📊 技能依赖分析

全局依赖图:
└─ disk_analyze (1.0.0)
   ├─ requires: network_diag (>=1.0.0) ✅
   └─ requires: env_check (>=1.0.0) ✅

技能 git_remote_manage (1.0.0):
├─ depends: git_merge (>=1.0.0) ✅
├─ depends: disk_usage (>=1.0.0) ✅
└─ conflicts: obsolete_tool ❌ (未安装)
```

#### `/skill_check`

**功能**: 验证所有技能依赖完整性

**输出**:
```
🔍 依赖检查报告

✅ 所有技能依赖完整
📦 技能数: 28
🔗 依赖总数: 15
⚠️  警告: 2 个可选依赖未安装
❌ 错误: 0
```

---

## 🧪 测试策略

### Day 1 测试

- 创建有依赖的技能样本
- 验证依赖图构建正确
- 检测循环依赖（A→B→A）
- 版本约束检查（>=, <, =）

### Day 2 测试

- 线性组合执行
- 并行分支执行
- 错误回滚触发
- 参数透传验证

### Day 3 测试

- YAML 测试定义加载
- 断言执行
- Mock subprocess 调用
- 覆盖率统计

---

## 📦 交付物清单

| 文件 | 类型 | 状态 |
|------|------|------|
| `enhancements/week16_skills/skill_dependencies.py` | 核心库 | ⏳ |
| `enhancements/week16_skills/skill_composer.py` | 核心库 | ⏳ |
| `enhancements/week16_skills/skill_tester.py` | 核心库 | ⏳ |
| `enhancements/week16_skills/week16_patch.py` | 补丁 | ⏳ |
| `tests/week16_dependencies_test.yaml` | 测试数据 | ⏳ |
| `tests/week16_composer_pipeline.yaml` | 测试数据 | ⏳ |
| `tests/week16_tester_skill.py` | 测试技能 | ⏳ |
| `WEEK16_DAY1_REPORT.md` | 报告 | ⏳ |
| `WEEK16_DAY2_REPORT.md` | 报告 | ⏳ |
| `WEEK16_DAY3_REPORT.md` | 报告 | ⏳ |
| `WEEK16_COMPLETION_REPORT.md` | 总结 | ⏳ |

---

## 🎯 时间估计

| Day | 任务 | 预估工时 |
|-----|------|----------|
| Day 1 | 依赖管理系统（4 小时） | 4h |
| Day 2 | 组合系统（5 小时） | 5h |
| Day 3 | 测试框架（4 小时） + 集成 | 4h |
| **总计** | — | **13h** |

---

## 📝 注意事项

1. **不破坏现有系统**: 所有新功能必须通过 patch 注入
2. **保持延迟注册**: 命令在 `__init__` 后注册
3. **YAML 兼容**: 新字段 `depends`, `conflicts` 必须可选
4. **错误友好**: 依赖问题应给出清晰修复建议
5. **性能**: 依赖分析应在启动时完成，不阻塞命令执行

---

## 🔄 后续规划（Week 17-18）

### Week 17: 智能化增强

- 自动技能生成（分析会话日志）
- 技能性能分析（Profiler）
- 技能推荐系统

### Week 18: 生态扩展

- 技能市场（远程仓库）
- 技能模板库
- 社区贡献指南

---

**路线图创建时间**: 2026-04-05 18:30 GMT+8  
**版本**: v1.0  
**状态**: ✅ 准备开始 Day 1
