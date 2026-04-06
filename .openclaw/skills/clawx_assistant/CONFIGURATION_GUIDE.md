# ClawX 配置参数指南 (Configuration Guide)

**版本**: v2.4 (Week 22)
**目标读者**: OpenClaw 宿主系统开发者、基于 ClawX 扩展功能的开发者。

---

## 1. 配置加载优先级

ClawX 的配置加载机制（`OpenClawConfigInjector`）支持多重覆盖，按照优先级从高到低依次为：

1. **环境变量** (`OPENCLAW_CONFIG`, `CLAWX_CACHE_CONFIG`, `CLAWX_PERMISSION_CONFIG`)
2. **标准输入** (`stdin` 包含的 `config` 字段，通过 `cli_contract_v1.py` 传入时生效)
3. **本地文件** (`config/system_config.yaml` 或 `config/config.json`)
4. **系统默认值** (硬编码在代码中的 fallback)

---

## 2. 全局配置字典 (System Config)

### 2.1 Cache (缓存配置)

控制命令执行结果的缓存，提升高频/只读命令的响应速度。

```yaml
cache:
  enabled: true                    # 是否全局开启缓存
  default_ttl_seconds: 300         # 默认缓存存活时间 (秒)
  max_size: 1000                   # 最大缓存条目数 (LRU 淘汰)
  whitelist: []                    # 白名单：如果非空，只有在列表中的命令才会被缓存
  blacklist:                       # 黑名单：在列表中的命令绝对不会被缓存
    - "bash_command_handler"
    - "quick_fix"
    - "update_config"
    - "git_add"
    - "git_commit"
    - "git_push"
    - "skill_suite"
    - "skill_workflow"
    - "skill_benchmark"
    - "skill_e2e"
```

### 2.2 Permission (权限配置)

控制危险命令的交互式确认机制。

```yaml
permission:
  auto_confirm: []                 # 自动确认列表：即使是 DANGEROUS 级别的命令，在此列表中也直接放行
  require_confirmation:            # 强制确认列表：即使是 READ_ONLY 级别的命令，在此列表中也必须通过 context.confirmed=true 放行
    - "delete_file_handler"
  blocked: []                      # 黑名单：在此列表中的命令将被彻底拦截，返回 403 (Forbidden)
```

### 2.3 Logging (日志配置)

控制结构化日志的输出格式。

```yaml
logging:
  level: "INFO"                    # 日志级别 (DEBUG, INFO, WARN, ERROR)
  format: "jsonl"                  # 格式：推荐使用 jsonl 方便聚合分析
  output: "file"                   # 输出目标：file (默认写入 /tmp/clawx_logs/), console, both
```

### 2.4 Observability (可观测性配置)

控制性能统计与全链路追踪。

```yaml
observability:
  enabled: true                    # 全局开关
  metrics_enabled: true            # 是否收集命令耗时和成功率指标
  trace_enabled: true              # 是否开启 trace_id 链路追踪（在 context 中附加 trace_id）
```

---

## 3. 宿主注入示例 (Host Injection)

作为 OpenClaw 宿主，如果您希望覆盖本地 YAML 文件中的设置，推荐使用环境变量：

```bash
export OPENCLAW_CONFIG='{
  "cache": {
    "enabled": true,
    "default_ttl_seconds": 60
  },
  "permission": {
    "auto_confirm": ["bash_command_handler"]
  }
}'

# 此时运行 cli_contract_v1.py 会使用环境变量中的配置，并深度合并到默认配置中
echo '{"command":"git_status_handler","args":{}}' | python3 .openclaw/skills/clawx_assistant/cli_contract_v1.py
```

如果你只关心某个特定的子模块，也可以单独注入：
```bash
export CLAWX_CACHE_CONFIG='{"enabled": false}'
export CLAWX_PERMISSION_CONFIG='{"auto_confirm": ["git_push"]}'
```
