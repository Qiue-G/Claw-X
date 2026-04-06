# ClawX 集成指南 (Contract v1)

**版本**: v2.4 (Week 22)
**更新日期**: 2026-04-06

本指南说明如何将 ClawX Assistant (v2.4) 作为符合 **OpenClaw Contract v1** 标准的技能集成到宿主系统中。

---

## 1. 核心集成入口

ClawX 已经全面升级为标准化的 CLI JSON 协议，所有的集成调用都应该通过唯一入口文件：

```bash
.openclaw/skills/clawx_assistant/cli_contract_v1.py
```

> **注意**: 旧的 `cli.py` 仍保留用于兼容和直接的人类交互测试，但系统级集成必须使用 `cli_contract_v1.py`。

---

## 2. 交互协议 (Contract v1)

### 2.1 请求格式 (Request)

宿主必须通过 **标准输入 (stdin)** 向 ClawX 传递 JSON 格式的请求。

**结构**:
```json
{
  "command": "命令名称",
  "args": {
    "参数名": "参数值"
  },
  "context": {
    "trace_id": "可选的追踪ID",
    "confirmed": false
  }
}
```

**示例**:
```bash
echo '{"command":"git_status_handler","args":{},"context":{"trace_id":"req-001"}}' | python3 .openclaw/skills/clawx_assistant/cli_contract_v1.py
```

### 2.2 响应格式 (Response)

ClawX 会向 **标准输出 (stdout)** 打印单行或多行 JSON，宿主只需解析最后输出的完整 JSON 对象。

**结构**:
```json
{
  "success": true,
  "output": "执行成功时的文本输出",
  "error": null,
  "error_code": null,
  "data": {
    "raw": "原始返回对象"
  },
  "meta": {
    "trace_id": "req-001",
    "duration_ms": 45,
    "cached": false,
    "command": "git_status_handler",
    "category": "READ_ONLY",
    "risk": "READ_ONLY",
    "cache_hit": false
  }
}
```

### 2.3 退出码 (Exit Codes)

- `0`: 成功 (`success: true`)
- `1`: 一般错误
- `2`: 参数非法 (`error_code: 1001`)
- `3`: 需要危险命令确认 (`error_code: 2003`)
- `4`: 命令不存在 (`error_code: 3001`)
- `5`: 执行超时 (`error_code: 4002`)

---

## 3. 配置注入 (Config Injector)

Week 22 引入了 `OpenClawConfigInjector`，允许宿主动态覆盖 ClawX 的内部配置。

### 3.1 环境变量注入 (最高优先级)

宿主可以通过设置环境变量 `OPENCLAW_CONFIG` 传递 JSON 配置：

```bash
export OPENCLAW_CONFIG='{
  "cache": {
    "enabled": true,
    "default_ttl_seconds": 60
  },
  "permission": {
    "auto_confirm": ["git_push"]
  }
}'

echo '{"command":"git_status_handler","args":{}}' | python3 .openclaw/skills/clawx_assistant/cli_contract_v1.py
```

### 3.2 独立子配置环境变量
- `CLAWX_CACHE_CONFIG`: 专门覆盖缓存设置
- `CLAWX_PERMISSION_CONFIG`: 专门覆盖权限设置

---

## 4. 危险命令确认机制

对于被分类为 `DANGEROUS` 的命令（如 `bash`, `quick_fix`），默认情况下如果宿主没有明确确认，将返回 `success: false` 和 `error_code: 2003`。

**如何自动确认**:
在请求的 `context` 中传入 `"confirmed": true`：

```json
{
  "command": "bash_command_handler",
  "args": {"cmd": "rm -rf /tmp/cache"},
  "context": {
    "confirmed": true
  }
}
```

---

## 5. 调试与排错

- **查看完整日志**: 所有的请求、执行详情和缓存命中情况都会写入 `.openclaw/skills/clawx_assistant/logs/` 或系统的临时日志目录 `/tmp/clawx_logs/`（格式为 JSONL）。
- **指标导出**: 可以使用 `core.observability_enhanced.get_metrics()` 获取命令耗时和错误率快照。
