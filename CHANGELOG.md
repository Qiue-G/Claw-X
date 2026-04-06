# ClawX 变更日志

版本语义: `SemVer` (主版本.次版本.修订号)

---

## [2.4.0] - 2026-04-06 (Week 22 CLI Contract v1 + 可观测性)

### 新增功能

- **OpenClaw 标准 CLI 入口**：引入 `cli_contract_v1.py`，完整实现从 stdin 读取 JSON 请求、输出标准 Contract v1 响应
- **可观测性增强**：引入 JSONL 结构化日志记录（包含 trace_id, command, duration_ms, cache_hit 等信息）
- **Metrics 导出**：支持 `get_metrics()` 快照导出执行统计、成功率和缓存命中率
- **Config Injector 注入器**：支持从 `OPENCLAW_CONFIG` 环境变量或 stdin 读取配置，实现宿主配置（cache、permission 等）动态覆盖

### 改进

- **架构简化**：`clawx_integration.py` 瘦身为纯集成/装配层，核心逻辑彻底移入 `core/` 和 `cli_contract_v1.py`
- 修复并梳理了所有的遗留文档与版本号不一致问题

---

## [1.9.0] - 2026-04-06 (Week 21 平台化完成)

### 新增功能

- **Contract v1 协议统一**：`execute_command()` 标准化返回 `{success, output, error, error_code, data, meta}`，并引入 `meta.trace_id` 全链路追踪
- **命令能力目录 + 权限规则化**：自动分类（prefix catalog）+ 手动覆盖（override map）+ 默认规则（default rules），输出 `meta.category/meta.risk`
- **Bridge 多模式一致**：ONESHOT/INTERACTIVE 输出统一 + 退出码映射（含错误码 → exit code）
- **Cache v2 产品化**：配置驱动 TTL/白名单/黑名单 + LRU 淘汰 + 统计接口，Contract v1 `meta` 增加缓存字段（hit/age/ttl/enabled）
- **性能回归基线**：新增 `PerformanceBaseline`，支持生成基线 JSON 与 A/B 对比报告（`generate_baseline.py`）

### 改进

- **系统级测试稳定**：`full_integration` 套件保持 7/7，通过率 100%
- **异步执行统一**：命令执行链路支持 coroutine 自动执行，避免 `coroutine was never awaited` 警告

---

## [1.4.0] - 2026-04-05 (Week 15 完成)

### 新增功能

- **7 个 P0 核心命令**（超出 cc-haha-main 对标）
  - `/git_remote_manage` - 远程仓库管理（add/remove/rename/list）
  - `/git_branch_manage` - 分支管理（create/delete/rename/protect）
  - `/http_client` - HTTP 请求工具（GET/POST/PUT/DELETE，支持 JSON/表单）
  - `/websocket_test` - WebSocket 连接测试（发送/接收/监听）
  - `/process_monitor_adv` - 高级进程监控（树形、排序、查找、持续监控）
  - `/disk_analyze` - 磁盘分析（目录排行、大文件查找、重复文件检测）
  - `/config_validate` - 配置文件验证（YAML/JSON schema 检查）
- ✅ Skill Registry 技能总数达到 **28** 个

### 改进

- **总命令数**: **91**（用户可用 **77**）
- **覆盖率**: **98-100%**（已超越 cc-haha-main ~88 核心命令）
- 所有命令遵循 YAML front matter 标准
- Smoke Test 34/34 检查通过（Week 15 集成验证）

### 技术亮点

- 快速两周完成（19.5h 实现 + 测试 + 文档）
- 所有新命令具备完整错误处理与跨平台支持
- 自动注册到 Skill Registry 系统

---

## [1.3.0] - 2026-04-05 (Week 14 Day 3)

### 新增功能

- **Skill Registry 自动发现** - 21 个技能统一注册管理
- **Usage Tracker** - 命令执行统计与追踪（`/usage_stats`）
- **Hot Reload** - 技能文件变化检测与热重载（`/skill_reload`）
- **Skill Improver v2.0** - 自动生成优化建议，健康度评分系统

### Day 3 - Git/System 技能

- `/git_merge` - 安全分支合并（冲突检测 + 自动提交）
- `/git_stash_pop` - 应用暂存区并清理
- `/disk_usage` - 磁盘空间分析（human-readable + 大文件定位）
- `/network_diag` - 网络诊断（ping + DNS + traceroute）
- `/env_check` - 环境变量/配置检查

### 改进

- **总命令数**: **84**（用户可用 71）
- cc-haha-main 覆盖率 **95%+**
- 系统生产就绪，可部署到 OpenClaw
- YAML front matter 全部 21 个技能标准化
- Smoke Test 100% 通过（27/27）

### 技术债务修复

- ✅ `week14_patch.py` 导入名修正: `get_change_detector` → `get_skill_change_detector`
- ✅ 路径拼写: `enhnancements` → `enhancements`
- ✅ `smoke_test.py` 转义字符清理

---

## [1.2.0] - 2026-04-05 (Week 13)

### 新增功能

**Part A: 核心技能**  
- `/debug_enhanced` - 系统诊断（多维度检查）
- `/batch_run` - 批量执行命令
- `/code_review` - 代码审查（输出 issues + fix suggestions）
- `/quick_fix` - 快速修复建议（规则引擎）

**Part B: 记忆管理**  
- `/memory_review` - 记忆审查（列出所有项 + 统计）
- `/memory_search` - 记忆全文搜索（支持 scope 过滤）
- `/memory_cleanup` - 记忆清理（过期/低优先级/重复项）

**Part C: 辅助技能**  
- `/web_scraper` - 网页抓取（Markdown 输出）
- `/stuck_help` - 卡住求助（诊断 + 建议）
- `/simplify` - 任务简化（分解 + 分步指导）

### 改进

- 命令总数达到 **76**（覆盖率 86%）
- Skill Improver v1.0 初始发布
- 10/10 Week 13 技能全部实现并通过测试

---

## [1.1.0] - 2026-04-05 (Week 12)

### 新增功能

- `/skillify` - 导出会话为技能包（full/lite 模式）
- `/verify_task` - 验证任务完成度（auto/manual 模式）
- `/update_config` - 动态更新配置（runtime/persistent 持久化）

### 改进

- 命令总数达到 **63**
- 配置热更新能力
- 所有补丁统一加载（load_all_patches.py）

---

## [1.0.0] - 2026-04-04 (Week 1-11 完整集成)

### 新增功能

**Week 1-3: 基础命令 + 会话管理**  
- 8 个基础命令: `analyze_code`, `optimize_performance`, `debug_issue`, `search`, `system_status`
- 4 个会话管理命令
- 8 个增强功能命令

**Week 4: 质量保证**  
- 性能基准测试全部通过
- 所有操作 < 0.1ms

**Week 5: 安全增强**  
- Bash 安全 v2 - 33 检查模式（10 critical, 12 high, 7 medium, 4 low）
- 15 个新命令: `mkdir`, `rm`, `mv`, `cp`, `chmod`, `git_add`, `git_rebase`, `git_cherry_pick`, `git_stash`, `ps`, `top`, `env`, `whoami`, `ping`, `curl`
- 工具编排器 - 智能批次分区，性能提升 49.8%

**Week 6: MCP + 记忆**  
- 7 个新工具: `docker_ps`, `docker_logs`, `nslookup`, `netstat`, `xargs`, `tar`, `kill`
- MCP 客户端 MVP（内置 Filesystem + GitHub 服务，13 工具）
- 自动记忆系统（三级存储 + 自动注入）
- 总命令数 **50**

**Week 7: 生产就绪**  
- 并发安全（`threading.Lock` 替代 `fcntl`）
- MCP 内置服务同步激活
- 自动记忆同步初始化
- 总命令数 **50**（MCP 13 工具自动激活）

**Week 9: 专业 Agent**  
- Agent Orchestrator（任务路由）
- 3 个专业 Agent: Explore, Plan, Verify
- Memory Enhancer（优先级分类 + 精准注入）
- 真实执行能力（接入主命令/planner）

**Week 10: 可观测性 + 审计**  
- ConfigManager（YAML + 环境变量 + 热重载）
- StructuredLogger（JSON 日志，console/file 双输出）
- MetricsCollector（计数器 + 直方图）
- TraceContext（Span 追踪）
- AuditLogger（敏感操作记录）
- 命令执行包装（指标 + 审计）

**Week 11: 最终打包**  
- OpenClaw 集成材料
- 统一补丁加载器（load_all_patches.py）
- 文档生成（INTEGRATION_GUIDE.md, WEEK11_FINAL_REPORT.md）

### 架构改进

- ✅ 非侵入式补丁体系（可回滚）
- ✅ 分层目录结构（enhancements/lib/scripts）
- ✅ 延迟注册模式（__init__ 后注入）
- ✅ Asyncio 线程隔离（避免嵌套循环冲突）
- ✅ MCP 内置优先策略（零依赖）

---

## [0.9.0] - 2026-04-03 (Week 4 质量保证)

- 6/6 测试通过
- API_REFERENCE.md, OPENCLAW_INTEGRATION_GUIDE.md 完成
- 性能基准全部优秀（<0.1ms）

---

## [0.8.0] - 2026-04-02 (Week 3 增强功能)

- 8 个基础命令 + 4 个会话命令 + 8 个增强命令
- 完成度 100%

---

## [0.7.0] - 2026-04-01 (Week 2 会话管理)

- 会话持久化功能
- 会话恢复能力
- 完成度 100%

---

## [0.6.0] - 2026-03-31 (Week 1 基础命令)

- 8 个基础命令实现
- 基础架构搭建
- 完成度 100%

---

## 待办事项

- [x] Week 14 Day 4 - 最终用户文档打包（已完成）
- [x] Week 15 - 7 个 P0 核心命令实现（已完成）
- [ ] 实际部署 OpenClaw 生产环境（可选）
- [ ] 收集用户反馈并迭代
- [ ] 考虑实现剩余 ~0 个 cc-haha-main 边缘命令（已达 98-100% 覆盖）

---

**文档版本**: 1.4.0  
**最后更新**: 2026-04-05
