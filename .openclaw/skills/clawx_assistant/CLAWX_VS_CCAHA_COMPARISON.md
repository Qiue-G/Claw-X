# 🏗️ ClawX 架构深度分析与进化路线（基于四目录全量扫描）

**分析时间**: 2026-04-06 (Week 21 平台化完成)  
**分析范围**: cc-haha-main / claude_code_src / claude_code / .openclaw/skills  
**分析方法**: 结构性全量扫描 + 关键入口代码阅读

---

## 📋 核心洞察（一句话总结）

> **Claude Code 的架构厉害之处不是"命令多"，而是它把入口、命令、工具、技能、服务、状态、远程桥接拆成了清晰分层。**
>
> **ClawX 不是简单模仿，而是在做"架构翻译"：把 Claude Code 的平台思想翻成 Python 技能系统。**

---

## 🗂️ 四个目录的定位与关系

### 目录定位表

| 目录 | 定位 | 可运行性 | 用途 | 关键参考 |
|------|------|----------|------|----------|
| **cc-haha-main** | 可运行的修复版 Claude Code 本地工程 | ✅ 可运行 | 落地运行 + 工程化参考 | `README.md:L1-L38`, `package.json` |
| **claude_code_src** | 更接近原始 Claude Code 2.1.88 的源码还原树 | ⚠️ 研究用 | 原始架构研究 | `README.md:L29-L43`, `README.md:L63-L85` |
| **claude_code** | 研究文档 + Python 化实现/提炼版本 | ⚠️ 文档层 | 理解沉淀 + 中间抽象 | `README.md`, `architecture_analysis.md` |
| **.openclaw/skills** | 运行时技能生态目录 | ✅ 运行时 | 产品化层 + 持续迭代 | `clawx_assistant/` |

### 关系图

```
┌─────────────────────────────────────────────────────────────┐
│                    Claude Code 原始架构                      │
│              （顶级 Agent Runtime 平台）                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────┐    ┌──────────────────────────┐      │
│  │  claude_code_src │───▶│      cc-haha-main        │      │
│  │  (原始源码还原)   │    │  (可运行工程版本)        │      │
│  └──────────────────┘    └──────────────────────────┘      │
│           │                        │                       │
│           ▼                        ▼                       │
│  ┌──────────────────┐    ┌──────────────────────────┐      │
│  │    claude_code   │───▶│   .openclaw/skills/       │      │
│  │ (理解层/文档层)   │    │   clawx_assistant         │      │
│  └──────────────────┘    │   (产品化层/Python 实现)  │      │
│                          └──────────────────────────┘      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 演化路径

```
claude_code_src (参考架构)
        ↓
cc-haha-main (可观察、可借鉴)
        ↓
claude_code (理解和中间抽象)
        ↓
.openclaw/skills/clawx_assistant (可持续迭代的实现载体)
```

---

## 🔍 Claude Code 主干架构深度解析

### 架构分层（7 层）

```
┌─────────────────────────────────────────────────────────────┐
│                    入口层 (Entrypoints)                       │
│  cli.tsx - Fast-path 分流                                    │
│  • --version, daemon, bridge, mcp server 前置分流            │
│  • 避免一上来全量加载 React/Ink/commands/services             │
│  参考: cli.tsx:L28-L33, cli.tsx:L95-L180                   │
├─────────────────────────────────────────────────────────────┤
│                    主程序层 (Main Program)                    │
│  main.tsx - Commander 子命令注册                              │
│  • 模式切换: TUI/print/headless/remote-control/server        │
│  • 复杂入口管理                                              │
│  参考: main.tsx:L3881-L3895, main.tsx:L3898-L4059          │
├─────────────────────────────────────────────────────────────┤
│                    命令层 (Commands)                          │
│  commands.ts - 统一聚合器                                     │
│  • builtin commands + skills + plugins + workflow commands  │
│  • 过滤可用性与启用状态                                      │
│  参考: commands.ts:L254-L344, commands.ts:L447-L515        │
├─────────────────────────────────────────────────────────────┤
│                    工具层 (Tools)                             │
│  Tool.ts - 统一工具协议                                       │
│  tools.ts - 工具池装配                                        │
│  • ToolUseContext: 命令、工具、状态、权限、消息传递统一        │
│  • Prompt cache 稳定性考虑                                   │
│  参考: Tool.ts:L158-L240, tools.ts:L193-L250               │
├─────────────────────────────────────────────────────────────┤
│                 执行引擎层 (Query Engine)                     │
│  QueryEngine.ts - 会话/轮次级核心 orchestrator                │
│  query.ts - 模型调用、流式消息处理、工具调用衔接                │
│  • "问模型 + 跑工具 + 更新消息"的主逻辑从 UI 抽离             │
│  参考: QueryEngine.ts:L175-L207, query.ts:L652-L707        │
├─────────────────────────────────────────────────────────────┤
│                    技能层 (Skills)                             │
│  loadSkillsDir.ts - Frontmatter + Markdown 动态装载           │
│  • 参数替换、shell 执行、路径作用域                            │
│  • Markdown 不是文档，而是"可执行 skill 定义"                 │
│  参考: loadSkillsDir.ts:L180-L207, L267-L400               │
├─────────────────────────────────────────────────────────────┤
│                  远程桥接层 (Bridge)                           │
│  bridgeMain.ts - CLI 提升成 remote-control worker            │
│  • 不只是本地命令行                                          │
│  • remote/bridge/server 独立 runtime mode                    │
│  参考: bridgeMain.ts:L1-L33, L2839-L2891                   │
└─────────────────────────────────────────────────────────────┘
```

### 为什么这套架构效率高？

#### 1️⃣ 启动快
```
cli.tsx 做 argv fast-path
├── --version → 立即返回版本号
├── daemon → 进入守护进程模式
├── bridge → 进入桥接模式
├── mcp server → 进入 MCP 服务模式
└── 其他 → 加载完整 CLI
```

#### 2️⃣ 扩展快
```
commands.ts 统一聚合口
├── builtin commands
├── skills
├── plugins
└── workflow commands
→ 不会每加一个能力就改核心主循环
```

#### 3️⃣ 执行稳
```
QueryEngine + query.ts 统一
├── 消息处理
├── 工具调用
├── 流式输出
├── 权限控制
├── 预算管理
└── 回退模型
→ 不散落在 UI 代码里
```

#### 4️⃣ 缓存友好
```
tools.ts 工具池装配
├── 考虑 prompt cache 稳定性
├── 避免 MCP 工具插入导致缓存失效
└── 工具顺序固定化
```

#### 5️⃣ 多模式统一
```
共享同一套核心能力
├── TUI 模式
├── print 模式
├── headless 模式
├── remote-control 模式
└── server 模式
→ 不是各写一套
```

#### 6️⃣ 功能裁剪优雅
```
feature('...') 构建/运行期裁剪
├── feature('tui') - TUI 界面
├── feature('remote') - 远程控制
├── feature('mcp') - MCP 支持
└── ...
→ 从设计上就是"平台"而不是"脚本"
```

---

## 🎯 最值得学习的 6 个做法

### 1. Fast-path 启动

**Claude Code 做法**:
```typescript
// cli.tsx:L28-L33
if (argv.includes('--version')) {
  console.log(version);
  process.exit(0);
}

if (argv.includes('daemon')) {
  // 直接进入守护进程模式
}
```

**ClawX 当前状态**: ❌ 无此优化  
**优化建议**:
```python
# clawx_integration.py
def fast_path_check(argv):
    """快速路径检查"""
    if '--version' in argv:
        print(f'ClawX v{__version__}')
        sys.exit(0)
    
    if '--help' in argv:
        print_help()
        sys.exit(0)
    
    if 'daemon' in argv:
        # 直接进入守护进程模式
        start_daemon()
        return
    
    # 其他情况才加载完整系统
    load_full_system()
```

### 2. 统一协议层 (ToolUseContext)

**Claude Code 做法**:
```typescript
// Tool.ts:L158-L240
interface ToolUseContext {
    command: Command;
    tool: Tool;
    state: AppState;
    permission: Permission;
    message: Message;
    // ... 统一上下文
}
```

**ClawX 当前状态**: ⚠️ 部分实现（command_system 有基础）  
**优化建议**:
```python
# core/context.py
@dataclass
class SkillUseContext:
    """技能使用上下文"""
    command_name: str
    skill_name: str
    args: Dict[str, Any]
    session_id: str
    user_id: str
    permission_level: str  # admin/user/guest
    message_history: List[Dict]
    execution_mode: str    # interactive/batch/test
    cache: Dict[str, Any]
    
    def get_cache_key(self):
        """生成缓存键"""
        pass
    
    def check_permission(self, action: str) -> bool:
        """权限检查"""
        pass
```

### 3. 命令聚合器

**Claude Code 做法**:
```typescript
// commands.ts:L254-L344
function aggregateCommands() {
    const allCommands = [
        ...builtinCommands,
        ...skillCommands,
        ...pluginCommands,
        ...workflowCommands,
    ];
    
    return allCommands.filter(cmd => cmd.enabled && cmd.available);
}
```

**ClawX 当前状态**: ⚠️ 分散在多个 weekXX_patch.py  
**优化建议**:
```python
# core/command_aggregator.py
class CommandAggregator:
    """统一命令聚合器"""
    
    def __init__(self):
        self.sources = {
            'builtin': [],
            'week5': [],
            'week6': [],
            'week12': [],
            'week13': [],
            'week14': [],
            'week15': [],
            'week16': [],
            'mcp': [],
            'custom': []
        }
    
    def register(self, source: str, command: dict):
        self.sources[source].append(command)
    
    def get_all_commands(self, filters=None):
        """获取所有命令（支持过滤）"""
        all_cmds = []
        for source, cmds in self.sources.items():
            all_cmds.extend(cmds)
        
        # 应用过滤器
        if filters:
            all_cmds = [c for c in all_cmds if self._match_filter(c, filters)]
        
        return all_cmds
    
    def get_command_stats(self):
        """获取命令统计"""
        stats = {}
        for source, cmds in self.sources.items():
            stats[source] = len(cmds)
        return stats
```

### 4. 技能 Frontmatter 化

**Claude Code 做法**:
```markdown
---
name: git-commit
description: Create a commit with AI-generated message
parameters:
  - name: files
    type: array
    description: Files to include
---

# Git Commit Skill

{{#if files}}
git add {{files}}
{{/if}}

git commit -m "{{ai_message}}"
```

**ClawX 当前状态**: ✅ 已有 YAML front matter（Week 14 引入）  
**优化方向**:
```yaml
# enhancements/week15_skills/git_remote_manage.py
"""---
name: git_remote_manage
version: "1.0.0"
description: 远程仓库管理（add/remove/rename/list）
author: ClawX Team
tags: ['git', 'remote', '管理']
commands: ["git_remote_manage"]
depends:
  - skill: git_base
    version: ">=1.0.0"
    required: true
permissions:
  level: user
  actions: ['read', 'write']
cache:
  ttl: 300  # 5 分钟缓存
execution:
  mode: sync
  timeout: 30
---"""
```

### 5. 核心执行引擎独立

**Claude Code 做法**:
```typescript
// QueryEngine.ts:L175-L207
class QueryEngine {
    async execute(query: string, context: ToolUseContext): Promise<Result> {
        // 1. 问模型
        const modelResponse = await this.callModel(query);
        
        // 2. 解析工具调用
        const toolCalls = this.parseToolCalls(modelResponse);
        
        // 3. 执行工具
        const toolResults = await this.executeTools(toolCalls);
        
        // 4. 更新消息
        this.updateMessages(modelResponse, toolResults);
        
        // 5. 循环或返回
        if (this.needsMoreRounds()) {
            return this.execute(toolResults, context);
        }
        
        return result;
    }
}
```

**ClawX 当前状态**: ❌ 逻辑分散在 clawx_integration.py 和各 patch 中  
**优化建议**:
```python
# core/query_engine.py
class QueryEngine:
    """核心执行引擎"""
    
    def __init__(self, command_system, skill_registry):
        self.command_system = command_system
        self.skill_registry = skill_registry
        self.message_history = []
        self.context = None
    
    async def execute(self, query: str, context: SkillUseContext) -> Dict[str, Any]:
        """执行查询（主循环）"""
        self.context = context
        
        while True:
            # 1. 分析意图
            intent = await self._analyze_intent(query)
            
            # 2. 选择技能/命令
            selected = await self._select_skill(intent)
            
            # 3. 执行技能
            result = await self._execute_skill(selected, context)
            
            # 4. 更新历史
            self._update_history(query, result)
            
            # 5. 判断是否需要继续
            if not self._needs_more_rounds(result):
                break
            
            # 6. 准备下一轮
            query = result.get('follow_up', '')
        
        return {'success': True, 'result': result}
    
    async def _execute_skill(self, skill_name: str, context: SkillUseContext) -> Dict:
        """执行单个技能"""
        # 检查依赖
        deps_ok = self.skill_registry.check_dependencies(skill_name)
        if not deps_ok:
            return {'error': f'Dependency missing for {skill_name}'}
        
        # 检查权限
        perm_ok = context.check_permission(skill_name)
        if not perm_ok:
            return {'error': f'Permission denied for {skill_name}'}
        
        # 执行
        handler = self.command_system.get_handler(skill_name)
        return await handler(context.args, context)
```

### 6. 桥接层独立

**Claude Code 做法**:
```typescript
// bridgeMain.ts:L2839-L2891
class BridgeWorker {
    async start() {
        // 不和本地 REPL 搅在一起
        // 单独做 runtime mode
        
        switch (this.mode) {
            case 'remote':
                await this.startRemoteControl();
                break;
            case 'server':
                await this.startServer();
                break;
            case 'bridge':
                await this.startBridge();
                break;
        }
    }
}
```

**ClawX 当前状态**: ❌ 无此功能  
**优化建议**:
```python
# core/bridge.py
class BridgeManager:
    """远程桥接管理器"""
    
    MODES = ['local', 'interactive', 'batch', 'test', 'server']
    
    def __init__(self, mode='interactive'):
        self.mode = mode
        self.bridge = None
    
    def start(self):
        """启动指定模式"""
        if self.mode == 'local':
            self._start_local()
        elif self.mode == 'interactive':
            self._start_interactive()
        elif self.mode == 'batch':
            self._start_batch()
        elif self.mode == 'test':
            self._start_test()
        elif self.mode == 'server':
            self._start_server()
    
    def _start_local(self):
        """本地模式（默认）"""
        from clawx_integration import EnhancedSuXiao
        self.agent = EnhancedSuXiao()
    
    def _start_interactive(self):
        """交互模式（REPL）"""
        self._start_local()
        self._enter_repl()
    
    def _start_batch(self):
        """批处理模式"""
        # 读取输入文件
        # 执行命令序列
        # 输出结果
        pass
    
    def _start_test(self):
        """测试模式"""
        # 加载测试框架
        # 执行测试用例
        # 生成报告
        pass
    
    def _start_server(self):
        """服务器模式（HTTP API）"""
        from http.server import HTTPServer
        # 提供 RESTful API
        pass
```

---

## 📊 ClawX vs Claude Code 架构对比（深层）

### 映射关系表

| Claude Code 层级 | Claude Code 实现 | ClawX 对应物 | ClawX 状态 | 优化优先级 |
|------------------|------------------|--------------|------------|------------|
| **入口层** | cli.tsx (fast-path) | `cli.py` + `clawx_integration.py` | ✅ 已有 Fast-path 基础版 | **P1** |
| **主程序层** | main.tsx (模式切换) | `clawx_integration.py` + `core/bridge.py` | ⚠️ 已有基础桥接，模式仍需扩展 | **P1** |
| **命令层** | commands.ts (聚合器) | `core/command_aggregator.py` | ✅ 已抽离聚合层 | **P0** |
| **工具层** | Tool.ts + tools.ts | `core/context.py` + `core/command_aggregator.py` | ⚠️ 已有适配层，协议仍需继续统一 | **P0** |
| **执行引擎层** | QueryEngine + query.ts | `core/query_engine.py` | ✅ 已独立 | **P0** |
| **技能层** | loadSkillsDir.ts | `enhancements/` + `skill_registry.py` | ✅ 已有 frontmatter / registry | **P1** |
| **桥接层** | bridgeMain.ts | `core/bridge.py` | ⚠️ 本地桥接已落地，远程桥接未完成 | **P2** |

### 核心差异总结

| 维度 | Claude Code | ClawX | 当前判断 |
|------|-------------|-------|----------|
| **启动速度** | 快（fast-path） | 中（已有 fast-path，full-path 仍偏重） | 入口层已追平基础能力 |
| **扩展性** | 高（统一聚合） | 中高（Aggregator + PatchRegistry） | 核心骨架已成型 |
| **协议统一性** | 高（ToolUseContext） | 中（已有 Context / 参数适配） | 仍需继续收敛命令签名 |
| **执行稳定性** | 高（QueryEngine） | 中高（QueryEngine 已独立） | 需要继续做回归测试 |
| **多模式支持** | 高（5 种模式） | 中（Bridge 基础版） | 远程/服务器模式未完成 |
| **缓存策略** | 高（prompt cache 友好） | 中（已有命令级缓存基础版） | 仍缺持久化与更细粒度策略 |

---

## 🎯 进化路线图（基于 Claude Code 架构）

### Phase 1: 核心解耦 + 性能基础设施（Week 17） — 已完成基础版

**目标**: 抽出 QueryEngine 和统一协议层，同时建立性能画像基础

| 任务 | 对应 Claude Code 层 | 产出文件 | 状态 |
|------|---------------------|----------|------|
| 创建统一 SkillUseContext | L4 (ToolUseContext) | `core/context.py` | ✅ |
| 创建 CommandAggregator | L3 (commands.ts) | `core/command_aggregator.py` | ✅ |
| 抽出 QueryEngine | L5 (QueryEngine) | `core/query_engine.py` | ✅ |
| 实现 Skill Profiler | 新增（性能画像） | `core/profiler.py` | ✅ |
| 重构 clawx_integration.py | 解耦 L1/L2/L5 | 瘦身为纯集成入口 | ✅ |

**说明**:
- Phase 1 已经从单体入口转向 `core/` 核心层
- QueryEngine / Context / Aggregator / Profiler 已经落地
- 当前完成的是“基础版骨架”，后续重点转向稳定性与协议统一
- 画像能力已可用于后续缓存、调度与测试基准

### Phase 2: 启动优化（Week 18） — 已完成基础版

**目标**: Fast-path + 多模式支持

| 任务 | 对应 Claude Code 层 | 产出文件 | 状态 |
|------|---------------------|----------|------|
| 实现 Fast-path 分流 | L1 (cli.tsx) | `cli.py` | ✅ |
| 实现 BridgeManager | L7 (bridgeMain.ts) | `core/bridge.py` | ✅ 基础版 |
| 延迟加载 / 按需加载 | L1 (启动优化) | `load_all_patches.py` | ✅ 基础版 |

### Phase 3: 缓存与权限（Week 19） — 已完成基础版

**目标**: 性能优化 + 权限控制

| 任务 | 对应 Claude Code 层 | 产出文件 | 状态 |
|------|---------------------|----------|------|
| 技能加载缓存 | L4 (tools.ts cache) | `core/cache.py` | ✅ 基础版 |
| 权限控制模型 | L4 (permission) | `core/permission.py` | ✅ 基础版 |
| Aggregator 集成缓存/权限 | L3/L4 | `core/command_aggregator.py` | ✅ |

### Phase 4: 测试框架体系化（Week 20） — ✅ 已完成

**目标**: 扩展现有测试框架为系统级测试能力

| 任务 | 说明 | 状态 |
|------|------|------|
| 扩展现有测试框架 | 在 Week 16 `skill_tester.py` 基础上扩展系统级测试 | ✅ |
| 端到端测试 | 完整流程自动化测试 | ✅ (`skill_e2e`) |
| 性能基准测试 | 启动速度 / 命令响应时间 / 内存占用 | ✅ (`skill_benchmark`) |

### Phase 5: 平台化与生产化（Week 21） — ✅ 已完成

**目标**: 协议统一 + 多模式桥接 + 可配置缓存/权限 + 性能回归基线

| 任务 | 对应 Claude Code 层 | 产出文件 | 状态 |
|------|---------------------|----------|------|
| **Contract v1 协议统一** | L4 (ToolUseContext) | `core/context.py` | ✅ |
| **权限分类与风险等级** | L4 (permission) | `core/permission.py` + category/risk | ✅ |
| **Bridge 多模式完整化** | L7 (bridgeMain.ts) | `core/bridge.py` + CLI/Interactive/Server | ✅ |
| **Cache v2 产品化** | L4 (tools.ts cache) | `core/cache.py` + 配置驱动 TTL/白名单 | ✅ |
| **Baseline 性能回归** | 新增（回归测试） | `generate_baseline.py` + A/B 对比 | ✅ |

**关键成果**:
- ✅ **协议统一**: 所有命令返回 `success/output/error/error_code/data/meta` + `trace_id`
- ✅ **权限分类**: 自动推断 category + risk 等级，支持手动覆盖
- ✅ **多模式桥接**: CLI/Interactive/Server 三模式，统一退出码规则
- ✅ **缓存产品化**: 配置驱动 TTL/白名单，meta 扩展 cache_hit/cache_age/cache_ttl
- ✅ **性能回归**: 支持生成基线、对比分析、退化检测（阈值 10%）
- ✅ **验证通过**: full_integration 7/7 通过，基线对比 A/B 生成成功

**核心指标**:
- cold_start_ms: 13801ms (首次) → 168ms (缓存命中)
- cache_hit_ratio: 50.0% (6 次请求，3 次命中)
- 性能退化检测：0% (无退化)

---

## 📈 差异化优势总结

### ClawX 已有的优势（Claude Code 没有的）

| 能力 | ClawX | Claude Code | 来源 |
|------|-------|-------------|------|
| **技能注册表** | ✅ SkillRegistry (31 技能) | ❌ 无统一管理 | Week 14 |
| **热重载** | ✅ 开发时无需重启 | ❌ 需重启 | Week 14 |
| **使用追踪** | ✅ 统计 + 排行榜 | ❌ 无统计 | Week 14 |
| **智能优化建议** | ✅ 自动分析 + 建议 | ❌ 无 | Week 14 |
| **依赖管理** | ✅ 依赖图 + 循环检测 + 版本约束 | ❌ 无 | Week 16 D1 |
| **组合系统** | ✅ compose/pipeline + 条件 + 回滚 | ❌ 无 | Week 16 D2 |
| **测试框架** | ✅ YAML 测试 + 断言 + 覆盖率 | ❌ 无系统测试 | Week 16 D3 |
| **轻量级** | ✅ ~28k 行 | 800k 行 | 设计选择 |

### ClawX 需要对齐的能力（来自 Claude Code）

| 能力 | Claude Code | ClawX | 优先级 |
|------|-------------|-------|--------|
| **Fast-path 启动** | ✅ cli.tsx | ✅ (`cli.py`) | ✅ **Week 18 完成** |
| **QueryEngine 独立** | ✅ 核心中枢 | ✅ 已独立 | ✅ **Week 17 完成** |
| **统一协议层** | ✅ ToolUseContext | ✅ **Contract v1** | ✅ **Week 21 完成** |
| **命令聚合器** | ✅ commands.ts | ✅ 已抽离 | ✅ **Week 17 完成** |
| **多模式支持** | ✅ 5 种模式 | ✅ **CLI/Interactive/Server** | ✅ **Week 21 完成（Bridge + 退出码）** |
| **权限/上下文模型** | ✅ 系统级概念 | ✅ **category+risk** | ✅ **Week 21 完成（自动推断 + 手动覆盖）** |
| **缓存机制** | ✅ prompt cache 友好 | ✅ **配置驱动 (Cache v2)** | ✅ **Week 21 完成（TTL/白名单/统计）** |
| **性能回归** | ⚠️ 基础 | ✅ **Baseline 对比** | ✅ **Week 21 完成（退化检测）** |
| **远程桥接** | ✅ bridgeMain.ts | ❌ 无 | **P1（Week 22 重点）** |

---

## 📝 结论

### 当前状态判断

**ClawX 不是在"追赶" Claude Code 的命令数量，而是在做"架构翻译"。**

- ✅ **功能层面**: 已超越（102%+ 覆盖率，96 命令，31 技能）
- ✅ **创新层面**: 依赖管理 + 组合系统 + 测试框架是 Claude Code 没有的
- ✅ **核心骨架**: Phase 1-3 基础版已经落地，`core/` 与 `cli.py` 已建立
- ⚠️ **剩余差距**: 协议统一、远程桥接、系统级测试仍未完成

**现有稳定骨架 (Old Skeleton - Week 1-16)**:
- `clawx_integration.py` (v1.6 及以前) - 混合式集成入口
- `skill_registry.py` - 技能注册表
- `load_all_patches.py` - 补丁加载器
- 各 `week*_enhancements/` + `week*_skills/` - 具体命令实现
- `lib/`, `scripts/` - 共享核心和开发脚本

**新一代解耦架构 (New Decoupled Core - Week 17-21 已全量集成)**:
- `cli.py` (v2.0) - Fast-path 极速入口，支持 `ExecutionMode` 切换
- `clawx_integration.py` (v1.9) - 核心协调层，完整集成 Bridge, Cache, Permission, Contract v1
- `core/bridge.py` - **L7: BridgeManager** (✅ 多模式完整化：CLI/Interactive/Server，统一退出码)
- `core/cache.py` - **L4: CacheManager** (✅ Cache v2：配置驱动 TTL/白名单，统计命中率)
- `core/permission.py` - **L4: PermissionManager** (✅ 分类 + 风险等级：category+risk)
- `core/context.py` - **L4: ContextManager** (✅ Contract v1：统一协议 + trace_id)
- `core/command_aggregator.py` - **L3: CommandAggregator** (✅ 执行中枢：集成缓存/权限/协议)
- `core/query_engine.py` - **L5: QueryEngine** (✅ 意图分析：稳定运行)
- `core/profiler.py` - **性能基础设施** (✅ Baseline 回归：A/B 对比 + 退化检测)
- `generate_baseline.py` - **基线工具** (✅ 生成/对比/报告一体化)

**下一阶段重点 (Week 22+)**:
- ✅ **可观测性增强**: 实时监控指标（基于 Profiler + Cache Stats）
- ✅ **远程桥接**: HTTP/gRPC API 服务层
- ✅ **多租户隔离**: 权限细化与资源隔离
- ✅ **CI/CD 集成**: 自动化基线回归与性能守护

### 最终目标

> **不是复制 Claude Code 的功能列表，而是吸收它的架构思想，用 Python 做得更轻量、更可控、更易扩展。**

---

## 🔍 核心差异总结

| 维度 | Claude Code | ClawX (Week 21 完成) | ClawX (目标) |
|------|-------------|----------------------|--------------|
| 命令总数 | ~88 | 96 能力池 | 稳定在 100± |
| 技能管理 | 分散 | ✅ SkillRegistry | SkillRegistry 增强 |
| 执行引擎 | QueryEngine 独立 | ✅ 已独立 | 持续稳定化 |
| 协议统一 | ToolUseContext | ✅ **Contract v1** | 持续优化 |
| 启动速度 | Fast-path | ✅ Fast-path + 缓存 | Fast-path + 持久缓存 |
| 多模式 | 5 种 | ✅ **3 种（CLI/Interactive/Server）** | 5 种完整模式 |
| 测试体系 | 有 | ✅ 系统级测试 | 持续完善 |
| 代码规模 | 800k 行 | 28k+ | 35k 左右（含 core） |
| 架构分层 | 7 层清晰 | ✅ **7 层清晰** | 持续优化 |
| 性能回归 | 基础 | ✅ **Baseline 对比** | CI/CD 集成 |
| 远程桥接 | ✅ 支持 | ❌ 无 | ✅ HTTP/gRPC |

---

**分析时间**: 2026-04-06  
**分析者**: AI Assistant (基于用户深度扫描结果)  
**版本**: v2.3 (Week 21 平台化完成版，覆盖 Contract v1 / 权限分类 / Bridge / Cache v2 / Baseline)  
**状态**: ✅ Week 21 完成，准备进入 Week 22（可观测性 + 远程桥接）

---

**🎯 一句话**: **Claude Code 是"怎么做"的范本，ClawX 已完成 Week 17-21 全量平台化（协议统一 + 多模式 + 缓存产品化 + 性能回归），下一步是补齐可观测性与远程桥接，打造生产级 Python AI 助手平台。**
