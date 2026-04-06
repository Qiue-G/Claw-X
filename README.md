# ClawX

ClawX 是一个以“按周演进”为组织方式的 AI 助手平台工程：通过补丁系统逐步叠加能力，最终形成清晰分层的核心架构（Contract v1、权限分类、多模式 Bridge、配置驱动 Cache、性能基线回归）。

## 快速开始

ClawX Assistant 位于 `.openclaw/skills/clawx_assistant/`。

### CLI（推荐）

```bash
python3 .openclaw/skills/clawx_assistant/cli.py --help
python3 .openclaw/skills/clawx_assistant/cli.py "git status"
python3 .openclaw/skills/clawx_assistant/cli.py --yes "bash rm -rf /tmp/test"
```

说明：
- `--yes/-y/--confirmed`：自动确认危险命令（写入 `context.confirmed=true`）
- ONESHOT 模式输出会通过 Bridge 统一格式化，并返回标准退出码

### Python 方式调用（调试/集成）

```bash
python3 - <<'PY'
import sys
from pathlib import Path

clawx_dir = Path('.openclaw/skills/clawx_assistant').resolve()
sys.path.insert(0, str(clawx_dir))

from clawx_integration import ClawXAssistant

assistant = ClawXAssistant(lazy=False)
print(assistant.command_system.execute_command('git_status_handler', args={}, context={}))
PY
```

## 测试

运行系统级测试套件（Week 20）：

```bash
python3 - <<'PY'
import sys
from pathlib import Path

clawx_dir = Path('.openclaw/skills/clawx_assistant').resolve()
sys.path.insert(0, str(clawx_dir))

from clawx_integration import ClawXAssistant

assistant = ClawXAssistant(lazy=False)
res = assistant.command_system.execute_command('skill_suite', args={'command': '--run full_integration'}, context={})
print(res.get('data', {}).get('raw', {}).get('stats'))
PY
```

## 性能基线（Week 21）

生成性能基线（含 cold start、命令耗时、缓存命中）：

```bash
python3 .openclaw/skills/clawx_assistant/generate_baseline.py generate
python3 .openclaw/skills/clawx_assistant/generate_baseline.py generate --output .openclaw/skills/clawx_assistant/data/baseline_A.json
python3 .openclaw/skills/clawx_assistant/generate_baseline.py generate --output .openclaw/skills/clawx_assistant/data/baseline_B.json
```

对比两次基线：

```bash
python3 .openclaw/skills/clawx_assistant/generate_baseline.py compare --old .openclaw/skills/clawx_assistant/data/baseline_A.json --new .openclaw/skills/clawx_assistant/data/baseline_B.json
```

## 架构与路线图

- 路线图与进度总览：.openclaw/skills/clawx_assistant/WEEK21_ROADMAP.md
- 对标与演进分析：.openclaw/skills/clawx_assistant/CLAWX_VS_CCAHA_COMPARISON.md
- 项目上下文入口：.openclaw/skills/clawx_assistant/PROJECT_CONTEXT_PROMPT.md

