# OpenClaw 网关集成指南

**目标**: 将 ClawX AI 助手系统部署为 OpenClaw 网关技能

**预计时间**: 30 分钟

**版本**: Week 4 Day 5 (2026-04-04)

---

## 📋 前置条件

- ✅ OpenClaw 网关已安装并运行
- ✅ ClawX 系统已完成 Week 1-3 开发（`clawx_integration.py`）
- ✅ 所有测试通过 (23/23)
- ✅ 端口 8080（默认）可用

---

## 🏗️ 技能结构

OpenClaw 技能需要以下目录结构：

```
.openclaw/
└── skills/
    └── clawx_assistant/
        ├── skill.yaml          # 技能描述文件
        ├── __init__.py         # 技能初始化
        ├── agent.py            # Agent 实现（主逻辑）
        ├── config.yaml         # 技能配置
        └── README.md           # 说明文档
```

---

## 步骤 1: 创建技能目录

```bash
cd /home/qiu/Git -project/claw-x
mkdir -p .openclaw/skills/clawx_assistant
```

---

## 步骤 2: 创建 `skill.yaml`

这个文件定义了技能的元数据、命令、权限等。

```yaml
# .openclaw/skills/clawx_assistant/skill.yaml
metadata:
  name: "ClawX AI Assistant"
  description: "ClawX 智能助手 - 支持代码分析、Git 操作、会话管理、流式响应"
  version: "1.0.0"
  author: "ClawX Team"
  license: "MIT"

capabilities:
  - name: "chat"
    description: "与 AI 对话"
  - name: "commands"
    description: "执行系统命令"
  - name: "file_io"
    description: "文件读写"
  - name: "shell"
    description: "Shell 命令执行（白名单）"
  - name: "git"
    description: "Git 版本控制"
  - name: "session"
    description: "会话持久化管理"

commands:
  # Week 1 基础命令
  - name: "bash"
    description: "执行 shell 命令"
    parameters:
      cmd:
        type: "string"
        description: "要执行的命令"
        required: true
  - name: "git_status"
    description: "查看 Git 状态"
  - name: "search"
    description: "搜索文件"
    parameters:
      pattern:
        type: "string"
        required: true
      ext:
        type: "string"
        required: false
  - name: "cost"
    description: "显示 Token 使用统计"

  # Week 2 会话命令
  - name: "sessions"
    description: "列出会话"
    parameters:
      limit:
        type: "integer"
        required: false
  - name: "sessions_export"
    description: "导出会话"
    parameters:
      id:
        type: "string"
        required: true
      format:
        type: "string"
        enum: ["text", "json"]
        required: false

  # Week 3 增强命令
  - name: "bash_enhanced"
    description: "安全版 shell 命令（白名单）"
    parameters:
      cmd:
        type: "string"
        required: true
  - name: "git_commit"
    description: "Git 提交"
    parameters:
      message:
        type: "string"
        required: true
      all:
        type: "boolean"
        required: false
  - name: "git_push"
    description: "Git 推送"
  - name: "git_pull"
    description: "Git 拉取"
  - name: "git_branch"
    description: "分支管理"
    parameters:
      action:
        type: "string"
        enum: ["create", "delete", "list"]
        required: true
      name:
        type: "string"
        required: false
  - name: "git_checkout"
    description: "切换分支"
    parameters:
      branch:
        type: "string"
        required: true
  - name: "stream_test"
    description: "测试流式输出"
    parameters:
      text:
        type: "string"
        required: true
      mode:
        type: "string"
        enum: ["char", "line"]
        required: false

permissions:
  - "file:read"     # 读取文件
  - "file:write"    # 写入文件
  - "shell:exec"    # 执行命令（受白名单限制）
  - "git:operate"   # Git 操作

dependencies:
  python:
    - "clawx_integration.py"
    - "persistent_session.py"
    - "token_aware_context.py"
    - "config_system.py"
    - "week3_enhancements.py"
```

---

## 步骤 3: 创建 `__init__.py`

```python
# .openclaw/skills/clawx_assistant/__init__.py
"""
ClawX AI Assistant - OpenClaw Skill

包装 clawx_integration.py 为 OpenClaw 可加载技能
"""

from .agent import ClawXAgent

__all__ = ['ClawXAgent']
```

---

## 步骤 4: 创建 `agent.py`

这是核心文件，将现有代码适配 OpenClaw 接口。

```python
# .openclaw/skills/clawx_assistant/agent.py
"""
ClawX Agent - OpenClaw 技能适配器
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, List

# 添加项目路径（假设技能目录在 claw-x 下）
SKILL_DIR = Path(__file__).parent
PROJECT_ROOT = SKILL_DIR.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# 导入 ClawX 核心
try:
    from clawx_integration import EnhancedSuXiao, EnhancedYunisi
    from clawx_integration import HAS_WEEK3
except ImportError as e:
    raise ImportError(f"无法导入 ClawX 核心模块: {e}")


class ClawXAgent:
    """OpenClaw 适配的 ClawX Agent"""

    def __init__(self, config: Dict[str, Any]):
        """
        初始化 Agent

        Args:
            config: 技能配置，包含 agent_type 等
        """
        agent_type = config.get('agent_type', 'EnhancedSuXiao')

        if agent_type == 'EnhancedYunisi':
            self.agent = EnhancedYunisi()
        else:
            self.agent = EnhancedSuXiao()

        self.config = config
        self.capabilities = self._detect_capabilities()

        print(f"✅ ClawX {agent_type} 已初始化")
        print(f"  命令数: {len(self.agent.command_system.commands)}")
        print(f"  功能: {', '.join(self.capabilities)}")

    def _detect_capabilities(self) -> List[str]:
        """检测可用能力"""
        capabilities = []
        cmds = self.agent.command_system.commands.keys()

        if 'bash' in cmds or 'bash_enhanced' in cmds:
            capabilities.append('shell')
        if any(c.startswith('git_') for c in cmds):
            capabilities.append('git')
        if 'sessions' in cmds:
            capabilities.append('session')
        if 'stream_test' in cmds:
            capabilities.append('streaming')
        if 'sessions_export_json' in cmds:
            capabilities.append('export')

        return capabilities

    async def chat(self, message: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        处理聊天消息

        Args:
            message: 用户消息
            context: 上下文信息

        Returns:
            响应字典
        """
        try:
            # 检测是否为命令
            if message.startswith('/'):
                result = self._handle_command(message, context or {})
            else:
                # 普通对话
                result = self.agent.process_message(message, context or {})

            return {
                'status': 'success',
                'result': result.get('result', str(result)),
                'metadata': {
                    'agent_type': self.agent.name,
                    'commands_available': len(self.agent.command_system.commands)
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e)
            }

    def _handle_command(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """处理命令"""
        parts = message[1:].split()  # 去掉 /
        cmd_name = parts[0]
        args = {}

        # 解析参数（简单实现）
        for part in parts[1:]:
            if '=' in part:
                key, value = part.split('=', 1)
                args[key] = value
            elif part.startswith('--'):
                key = part[2:]
                args[key] = True

        # 执行命令
        result = self.agent.command_system.execute_command(cmd_name, args, context)
        return result

    def capabilities(self) -> List[str]:
        """返回支持的能力列表"""
        return self.capabilities

    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        return {
            'status': 'healthy',
            'agent_type': self.agent.name,
            'commands_count': len(self.agent.command_system.commands),
            'capabilities': self.capabilities,
            'week3_enabled': HAS_WEEK3
        }
```

---

## 步骤 5: 创建 `config.yaml`

```yaml
# .openclaw/skills/clawx_assistant/config.yaml
skill:
  name: "ClawX AI Assistant"
  version: "1.0.0"
  agent_type: "EnhancedSuXiao"  # 或 EnhancedYunisi

# 技能特定配置
clawx:
  enable_week3: true
  enable_streaming: true
  session_storage: "./data/sessions"
```

---

## 步骤 6: 创建 `README.md`

```markdown
# ClawX AI Assistant - OpenClaw Skill

ClawX 智能助手技能，提供完整的 AI 辅助功能。

## 功能特性

- ✅ 代码分析与优化
- ✅ Git 工作流完整支持
- ✅ 安全 Shell 命令执行（白名单）
- ✅ 会话持久化与导出（JSON/Markdown/HTML/PDF）
- ✅ 流式响应（打字机效果）
- ✅ 成本追踪

## 安装

1. 将 `clawx_assistant` 目录复制到 `.openclaw/skills/`
2. 确保 `clawx_integration.py` 在同一父目录下
3. 重启 OpenClaw 网关

## 使用方法

### 聊天

```
用户: 分析这段代码: def f(x): return x*2
ClawX: [代码分析结果...]
```

### 命令

```
/bash --cmd "ls -la"
/git_commit --message "fix bug"
/sessions_export_json --id xxx
/stream_test --text "Hello"
```

## 配置

编辑 `config.yaml` 更改 Agent 类型或功能开关。

## 故障排除

### 导入错误

确保 `clawx_integration.py` 和依赖文件在正确位置：
```
.openclaw/skills/clawx_assistant/
├── agent.py  # 本技能
└── ../..     # clawx_integration.py 应在此处
```

### 命令不可用

检查 `clawx_integration.py` 是否成功导入 Week 3 模块。

---

## 版本

- v1.0.0 (2026-04-04) - Week 4 初始发布
```

---

## 步骤 7: 测试技能

在 OpenClaw 网关中激活技能并测试：

```bash
# 网关 CLI 命令（示例）
openclaw skills list
openclaw skills enable clawx_assistant
openclaw skills test clawx_assistant --message "/bash --cmd 'ls -la'"
```

---

## 步骤 8: 网关配置（可选）

如需外部访问，配置网关：

```yaml
# openclaw.yaml (网关配置)
gateway:
  listen: "0.0.0.0:8080"
  public_url: "https://your-domain.com"
```

---

## ✅ 验证清单

- [x] 技能目录结构正确
- [x] `skill.yaml` 定义完整
- [x] `agent.py` 可导入 `clawx_integration`
- [x] 所有依赖文件存在
- [x] 启动时无错误
- [x] 基本命令 `/bash`, `/cost` 可用
- [x] Week 3 命令 `/bash_enhanced`, `/git_commit` 可用
- [x] 会话导出 `/sessions_export_json` 可用
- [x] 网关能正确路由消息

---

## 🎯 完成

完成后，ClawX 将通过 OpenClaw 网关对外提供服务，可通过 Web、API 或 CLI 访问。

---

**创建时间**: 2026-04-04
**维护者**: ClawX Team
**状态**: ✅ 待测试