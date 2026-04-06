# ClawX Contract v1 API Reference

**版本**: v2.4 (Week 22)
**目标读者**: OpenClaw 宿主系统开发者、基于 ClawX 扩展功能的开发者。

---

## 1. 协议概述

ClawX 已经完全升级并遵循 **OpenClaw Contract v1**。
与宿主的通信方式是基于 **STDIN** 接收 JSON 字符串，并通过 **STDOUT** 返回一行 JSON 字符串。
所有请求均必须经过 `cli_contract_v1.py` 脚本处理。

---

## 2. Request 结构

### JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["command", "args"],
  "properties": {
    "command": {
      "type": "string",
      "description": "需要执行的命令名"
    },
    "args": {
      "type": "object",
      "description": "命令所需的参数键值对"
    },
    "context": {
      "type": "object",
      "description": "上下文信息，例如追踪ID、是否确认等",
      "properties": {
        "trace_id": {
          "type": "string",
          "description": "全链路追踪 ID。如果不传，系统会自动生成 uuid。"
        },
        "confirmed": {
          "type": "boolean",
          "description": "当调用 DANGEROUS 级别命令时，若此值为 true 则跳过交互式确认。默认 false。"
        }
      }
    }
  }
}
```

### 示例

```json
{
  "command": "git_status_handler",
  "args": {},
  "context": {
    "trace_id": "req-001",
    "confirmed": false
  }
}
```

---

## 3. Response 结构

### JSON Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["success", "output", "error", "error_code", "data", "meta"],
  "properties": {
    "success": {
      "type": "boolean",
      "description": "命令是否执行成功"
    },
    "output": {
      "type": "string",
      "description": "执行成功时的主要文本结果"
    },
    "error": {
      "type": ["string", "null"],
      "description": "执行失败时的错误详情"
    },
    "error_code": {
      "type": ["integer", "null"],
      "description": "错误码（例如 1001 参错，2003 需确认，3001 找不到，4002 超时）"
    },
    "data": {
      "type": "object",
      "properties": {
        "raw": {
          "type": ["object", "string", "null"],
          "description": "底层处理函数返回的原始对象"
        }
      }
    },
    "meta": {
      "type": "object",
      "description": "本次执行的元数据与系统状态",
      "properties": {
        "trace_id": {
          "type": "string",
          "description": "回传请求时的 trace_id，或系统生成的 uuid"
        },
        "duration_ms": {
          "type": "integer",
          "description": "耗时（毫秒）"
        },
        "command": {
          "type": "string",
          "description": "执行的命令名称"
        },
        "category": {
          "type": "string",
          "description": "系统推断的命令类别（如 READ_ONLY, LOCAL_WRITE, DANGEROUS 等）"
        },
        "risk": {
          "type": "string",
          "description": "系统推断的危险等级"
        },
        "cached": {
          "type": "boolean",
          "description": "是否命中了缓存（旧版字段，同 cache_hit）"
        },
        "cache_hit": {
          "type": "boolean",
          "description": "是否命中了缓存"
        },
        "cache_age_ms": {
          "type": ["integer", "null"],
          "description": "如果命中缓存，该缓存已存在的时长"
        },
        "cache_ttl_ms": {
          "type": ["integer", "null"],
          "description": "如果命中缓存，该缓存的最大存活期"
        }
      }
    }
  }
}
```

### 成功示例

```json
{
  "success": true,
  "output": "On branch main\nYour branch is up to date with 'origin/main'.\n\nnothing to commit, working tree clean",
  "error": null,
  "error_code": null,
  "data": {
    "raw": "On branch main..."
  },
  "meta": {
    "trace_id": "req-001",
    "duration_ms": 45,
    "cached": true,
    "command": "git_status_handler",
    "category": "READ_ONLY",
    "risk": "READ_ONLY",
    "cache_hit": true,
    "cache_age_ms": 1200,
    "cache_ttl_ms": 10000
  }
}
```

### 失败示例 (需确认)

```json
{
  "success": false,
  "output": "",
  "error": "Command bash_command_handler requires confirmation",
  "error_code": 2003,
  "data": {
    "raw": null
  },
  "meta": {
    "trace_id": "req-002",
    "duration_ms": 2,
    "cached": false,
    "command": "bash_command_handler",
    "category": "DANGEROUS",
    "risk": "DANGEROUS",
    "needs_confirmation": true
  }
}
```

---

## 4. 退出码约定 (Exit Codes)

宿主除了读取 JSON 外，也可以通过检查进程的退出码快速判断状态：

| 退出码 | 含义 | 说明 |
|---|---|---|
| `0` | 成功 | `success` 为 true |
| `1` | 通用失败 | 未知错误或 `error_code` 未匹配下方特定值 |
| `2` | 格式非法 | `error_code: 1001` (JSON 解析失败或必填项缺失) |
| `3` | 需要确认 | `error_code: 2003` (调用危险命令且 context.confirmed != true) |
| `4` | 命令不存在 | `error_code: 3001` |
| `5` | 执行超时 | `error_code: 4002` |
