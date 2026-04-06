# OpenClaw 深度整合 Claude Code 架构计划
## 目标：让 OpenClaw 拥有自己的 AI 模型能力

### 愿景
将 Claude Code 的优秀设计理念整合到 OpenClaw，同时支持本地推理后端，实现：
- ✅ 强大的工具系统
- ✅ MCP (Model Context Protocol) 支持
- ✅ 会话管理 & 历史记录
- ✅ 本地模型推理
- ✅ 灵活的插件架构

---

## Phase 1: 模型层 - 本地推理后端 (当前优先)

### 1.1 配置 Ollama 提供商
OpenClaw 已允许 `ollama` 插件，需添加配置：

```json
{
  "models": {
    "providers": {
      "ollama": {
        "baseUrl": "http://localhost:11434",
        "api": "openai-completions",
        "models": [
          {
            "id": "llama3:70b",
            "name": "Llama 3 70B"
          },
          {
            "id": "codellama:34b",
            "name": "Code Llama 34B"
          },
          {
            "id": "mistral:7b",
            "name": "Mistral 7B"
          }
        ]
      }
    }
  },
  "agents": {
    "defaults": {
      "model": {
        "primary": "ollama/llama3:70b",
        "fallbacks": ["custom-custom8a/stepfun/step-3.5-flash:free"]
      }
    }
  }
}
```

**操作步骤**：
1. 确保本地运行 Ollama: `ollama serve`
2. 拉取模型: `ollama pull llama3:70b`
3. 更新 `~/.openclaw/openclaw.json`
4. 重启网关: `openclaw gateway restart`

### 1.2 集成 vLLM (可选，高性能)
对于拥有 GPU 的用户，可部署 vLLM 服务器：

```json
{
  "models": {
    "providers": {
      "vllm": {
        "baseUrl": "http://localhost:8000",
        "api": "openai-completions"
      }
    }
  }
}
```

---

## Phase 2: 工具系统增强 (借鉴 Claude Code)

### 2.1 分析 Claude Code Tool.ts 架构
从源码中提取关键设计模式：
- **工具注册机制** - 动态发现和装载
- **权限系统** - 细粒度权限控制（alwaysAllow/alwaysDeny/alwaysAsk）
- **进度回调** - 异步工具进度通知
- **JSX 渲染** - 工具返回富文本 UI
- **多模态支持** - 图片、REPL、WebSearch 等 40+ 工具

### 2.2 创建 OpenClaw Enhanced Tools Skill
将 Claude Code 的工具实现移植为 OpenClaw 技能：
- `bash-tool` - 执行 shell 命令
- `file-read-tool` - 读取文件
- `file-edit-tool` - 编辑文件
- `web-search-tool` - 网页搜索
- `grep-tool` - 代码搜索
- `glob-tool` - 文件匹配
- `task-tool` - 任务管理
- `agent-tool` - 创建子代理

**技能结构**：
```
~/.openclaw/skills/claude-tools/
├── SKILL.md
├── tools/
│   ├── BashTool.ts
│   ├── FileReadTool.ts
│   ├── FileEditTool.ts
│   ├── WebSearchTool.ts
│   ├── GrepTool.ts
│   ├── GlobTool.ts
│   ├── TaskTool.ts
│   └── ...
├── package.json
└── references/
```

### 2.3 实现工具抽象层
在 OpenClaw 中创建统一的工具接口，兼容现有技能系统和新工具：

```typescript
interface ClawTool {
  name: string
  description: string
  inputSchema: JSONSchema
  permissions: ToolPermission[]
  async execute(params: any, ctx: ToolContext): Promise<ToolResult>
}
```

---

## Phase 3: MCP (Model Context Protocol) 支持

### 3.1 MCP 服务器集成
Claude Code 已内置 MCP 客户端实现。提取关键组件：
- `MCPServerConnection` - 服务器连接管理
- `ListMcpResourcesTool` - 资源发现
- `ReadMcpResourceTool` - 资源读取
- MCP 工具动态装载

### 3.2 创建 `openclaw-mcp` 技能
- 支持stdio和SSE传输
- 配置多个 MCP 服务器
- 自动从服务器加载可用工具

示例配置：
```json
{
  "mcpServers": [
    {
      "id": "filesystem",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed"]
    },
    {
      "id": "github",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_TOKEN": "..."
      }
    }
  ]
}
```

---

## Phase 4: 会话与历史管理 (借鉴 Claude Code)

### 4.1 Session Memory 服务
Claude Code 的 `src/services/SessionMemory/` 提供：
- 跨会话记忆
- 长期偏好存储
- 摘要压缩

移植为 OpenClaw 技能：`session-memory`

### 4.2 增强的 Message History
Claude Code 的 `src/assistant/sessionHistory.ts` 实现：
- 消息链式管理
- 压缩算法
- Token 计数

移植为 `history-manager` 技能

---

## Phase 5: 终端 UI 与交互 (可选)

Claude Code 使用 React + Ink 构建交互式终端 UI。可选整合：
- 交互式命令界面
- 实时进度显示
- 表格和列表视图
- 颜色和图标

创建 `ink-ui` 技能用于复杂交互场景

---

## Phase 6: 权限与安全系统

移植 Claude Code 的权限模型：
- **Permission Mode**: `default`, `alwaysAllow`, `alwaysDeny`, `ask`
- **规则引擎**: 基于工具、路径、参数的 matching
- **Denial Tracking**: 持久化拒绝记录

实现为 `permission-manager` 技能

---

## 实施路线图

### Week 1: 模型层就绪
- [ ] 安装并配置 Ollama
- [ ] 测试本地模型调用
- [ ] 验证 fallback 机制

### Week 2: 工具系统 MVP
- [ ] 移植 5 个核心工具 (Bash, FileRead, FileEdit, Grep, Glob)
- [ ] 创建 `claude-tools` 技能
- [ ] 测试工具执行

### Week 3: MCP 集成
- [ ] 实现 MCP 连接器
- [ ] 配置 filesystem MCP 服务器
- [ ] 测试资源读取和工具调用

### Week 4: 会话记忆
- [ ] 集成 SessionMemory 服务
- [ ] 测试跨会话信息持久化

### Week 5: 测试与优化
- [ ] 端到端测试
- [ ] 性能调优
- [ ] 文档更新

---

## 风险与缓解

| 风险 | 缓解 |
|------|------|
| TypeScript → OpenClaw 技能移植复杂度 | 分阶段实施，先核心后扩展 |
| 本地模型性能不足 | 提供 fallback 到云端 API |
| MCP 服务器兼容性 | 选择成熟服务器先支持 |
| 安全风险 | 严格权限控制，默认 deny |

---

## 成功标准

- ✅ 能够使用本地 Llama 3 70B 完成代码任务
- ✅ 至少 30 个 Claude Code 工具可用
- ✅ MCP 服务器动态加载工作
- ✅ 会话历史保持 1000+ 消息
- ✅ 工具调用权限可控

---

## 开始执行

准备好后就告诉我，我会：
1. 配置 Ollama 提供商
2. 开始移植工具系统
3. 逐步实现各 Phase

你想从 Phase 1 开始吗？还是先看看某个部分的详细设计？
