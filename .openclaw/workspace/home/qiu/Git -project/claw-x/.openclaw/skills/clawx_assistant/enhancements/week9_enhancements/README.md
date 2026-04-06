# Week 9 专业 Agent 系统

## 目标
将 ClawX 从“单 Agent + 工具”升级为“多角色协作、任务自动化”的工作流系统。

## 核心能力

### 1. 专业 Agent（Specialist Agents）
在现有苏晓/尤妮丝基础上，新增三个角色化子 Agent：

- `ExploreAgent`
  - 职责：信息探索、代码检索、上下文收集
  - 特点：侧重搜索、发现、广度优先

- `PlanAgent`
  - 职责：任务分解、方案设计、步骤规划
  - 特点：结构化、依赖分析、资源预估

- `VerifyAgent`
  - 职责：结果校验、回归检查、风险识别
  - 特点：严谨、对比、边界测试

### 2. Agent Orchestrator
主 Agent 的调度器，根据用户请求的性质自动路由到合适的子 Agent：

- 指令识别与分类
- 子 Agent 调用与结果整合
- 多 Agent 串联场景支持

### 3. 记忆增强（Memory Enhancer）
升级 Week 6/7 的记忆系统：

- 智能记忆提取：自动识别长期价值信息
- 记忆注入策略：按相关性/时效性分级
- 避免噪声：过滤临时/低质量上下文

---

## 文件结构

```
week9_enhancements/
├── specialist_agents.py    # Explore/Plan/Verify 实现
├── agent_orchestrator.py   # 主调度器
├── memory_enhancer.py      # 记忆增强模块
├── week9_patch.py          # 补丁集成到主类
├── test_week9_basic.py     # 集成测试
└── README.md               # 文档
```

---

## 设计原则

- **轻量优先**：先实现骨架，再逐步增强
- **兼容性**：不破坏 Week 1-7 现有功能
- **自包含**：可以通过补丁机制独立回滚
- **可观测**：每个子 Agent 的决策可记录和回溯

---

## 实现顺序（建议）

- Day 1: `specialist_agents.py` 基础骨架
- Day 2: `agent_orchestrator.py` 路由逻辑
- Day 3: `memory_enhancer.py` 升级记忆
- Day 4: `week9_patch.py` 集成测试
- Day 5: 验证与报告

---

## 与现有系统关系

- 继承现有 `EnhancedSuXiao` / `EnhancedYunisi` 的能力
- 复用命令系统（command_system）
- 共享 MCP 客户端和自动记忆
- 通过 `week9_patch.py` 动态注入
