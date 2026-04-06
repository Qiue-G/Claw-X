# ClawX AI Assistant

ClawX 智能助手 - 代码分析、Git 操作、会话管理、流式响应

## 功能

- ✅ 代码分析和 Git 操作
- ✅ 会话持久化管理
- ✅ 流式响应输出
- ✅ **80 个系统命令**（Week 20 测试体系化完成）
  - 用户可直接调用的命令：80 个
  - 不包含 MCP 内置工具（13 个：Filesystem 8 + GitHub 5）
  - 统计口径：只统计用户可直接调用的系统命令
- ✅ MCP 协议支持（13+ 工具）
- ✅ 自动记忆与学习
- ✅ Agent Orchestrator（专业 Agent 系统）
- ✅ 可观测性和审计日志
- ✅ 技能导出（skillify）
- ✅ 任务验证（verify）
- ✅ 动态配置（updateConfig）
- ✅ 系统诊断（debug_enhanced）
- ✅ 批量执行（batch_run）
- ✅ 代码审查（code_review）
- ✅ 快速修复（quick_fix）
- ✅ 记忆管理（memory_review/search/cleanup）
- ✅ 网页抓取（web_scraper）
- ✅ 卡住求助（stuck_help）
- ✅ 任务简化（simplify）
- ✅ 技能使用统计（usage_stats）
- ✅ 技能优化建议（skill_improve）
- ✅ 技能热重载（skill_reload）
- ✅ 安全分支合并（git_merge）
- ✅ 应用暂存区（git_stash_pop）
- ✅ 磁盘空间分析（disk_usage）
- ✅ 网络诊断（network_diag）
- ✅ 环境检查（env_check）
- ✅ 远程仓库管理（git_remote_manage）
- ✅ 分支管理（git_branch_manage）
- ✅ HTTP 请求（http_client）
- ✅ WebSocket 测试（websocket_test）
- ✅ 高级进程监控（process_monitor_adv）
- ✅ 磁盘分析（disk_analyze）
- ✅ 配置验证（config_validate）
- ✅ Skill Registry 自动发现（28 个技能）
- ✅ **技能依赖管理**（skill_dependencies）- Week 16
- ✅ **技能组合系统**（skill_composer）- Week 16
- ✅ **测试框架**（skill_tester）- Week 16
- ✅ **测试套件运行**（skill_suite）- Week 20
- ✅ **工作流测试**（skill_workflow）- Week 20
- ✅ **E2E 测试**（skill_e2e）- Week 20
- ✅ **性能基准测试**（skill_benchmark）- Week 20
- ✅ **断言引擎扩展**（output_non_empty, fields_exist）- Week 20
- ✅ **异步命令支持**（MCP handler 真正执行）- Week 20
- ✅ **测试覆盖率 100%**（full_integration 7/7 通过）- Week 20

## 命令示例

```bash
# 查看系统状态
/system_status

# 执行 bash 命令
/bash --cmd "ls -la"

# Git 操作
/git_status
/git_diff

# 搜索代码
/search --pattern "TODO"

# MCP 工具
/mcp_tools

# 记忆操作
/memory_add --key "project" --value "ClawX"

# Week 12 新增
/skillify --mode full
/verify_task --mode auto
/update_config --key "system.log_level" --value "DEBUG"

# Week 13 新增
/debug_enhanced --auto              # 系统诊断
/batch_run --commands "cmd1; cmd2"  # 批量执行
/code_review --file src/main.py     # 代码审查
/quick_fix --error "KeyError"       # 快速修复
/memory_review                      # 记忆审查
/memory_search --query "project"    # 记忆搜索
/memory_cleanup                     # 记忆清理
/web_scraper --url "https://..."    # 网页抓取
/stuck_help                         # 卡住求助
/simplify --task "complex task"     # 简化任务

# Week 14 新增 (Day 1-3)
/usage_stats                        # 命令使用统计
/skill_improve                      # 技能优化建议
/skill_reload                       # 技能热重载
/git_merge feature/branch-name     # 安全合并分支
/git_stash_pop                      # 应用暂存区并清理
/disk_usage --find-large           # 磁盘空间分析 + 大文件查找
/network_diag example.com          # 网络诊断
/env_check                          # 环境变量/配置检查

# Week 15 新增 (P0 核心命令)
/git_remote_manage --list                       # 列出远程仓库
/git_remote_manage --add origin https://...    # 添加远程
/git_branch_manage --create feature/xxx         # 创建分支
/git_branch_manage --delete old-branch          # 删除分支
/http_client --method GET --url https://...     # HTTP 请求
/websocket_test --host example.com --port 8080  # WebSocket 测试
/process_monitor_adv --tree --sort cpu          # 高级进程监控（树形、排序）
/disk_analyze --top 20 --path /home              # 目录大小排行 + 大文件
/disk_analyze --find-duplicates --path /data    # 重复文件检测
/config_validate --file config.yaml             # 配置文件验证

# Week 16 新增（技能管理）
/skill_dependencies check                       # 技能依赖分析（依赖图、版本约束、循环检测）
/skill_composer run workflow.yaml               # 技能组合系统（多技能编排、工作流、条件执行）
/skill_test tests/skill_test.yaml               # 测试框架（YAML 测试定义、断言引擎、覆盖率）

# Week 20 新增（测试体系化）
/skill_suite --run full_integration             # 测试套件运行（批量执行测试套件）
/skill_workflow --run deploy_pipeline           # 工作流测试（CI/CD 流水线测试）
/skill_e2e --run simple_chat                    # E2E 测试（端到端集成测试）
/skill_benchmark full                           # 性能基准测试
```

## 版本

**1.9.0-dev** - Week 20 测试体系化完成（80 命令，100% 测试覆盖率）
- 新增 4 个 P0 测试命令（skill_suite, skill_workflow, skill_e2e, skill_benchmark）
- 断言引擎扩展（output_non_empty, fields_exist, success 自动推断）
- 异步命令支持（MCP handler 真正执行，修复 RuntimeWarning）
- 双层防护（command_aggregator + skill_tester 自动检测协程）
- full_integration 测试套件：7/7 测试，100% 通过率
- 质量修复：5 个质量问题（变量未定义、函数重复、路径绑定、结果类型、文案不一致）

**1.8.0** - Week 17-19 基础架构整合（80 命令）
- 核心解耦 - core/ 目录独立
- Bridge 模式 - 解耦技能与核心
- Cache 系统 - 性能优化
- Permission 系统 - 权限管理
- 技能加载机制改进
- 命令注册流程优化

**1.7.0** - Week 16 技能管理（80 命令）
- 技能依赖管理（skill_dependencies）- 依赖图分析、版本约束检查、循环依赖检测
- 技能组合系统（skill_composer）- 多技能编排、工作流定义、条件执行
- 测试框架（skill_tester）- YAML 测试定义、断言引擎、覆盖率报告

**1.4.0** - Week 15 完成（91 命令，98-100% 覆盖率）
- 新增 7 个 P0 核心命令（git_remote_manage, git_branch_manage, http_client, websocket_test, process_monitor_adv, disk_analyze, config_validate）
- Skill Registry 自动发现 28 个技能
- 完成 cc-haha-main ~88 核心命令对标，总命令数超越

1.3.0 - Week 14 Day 3 完成（84 命令，95%+ 覆盖率）
- Skill Registry 自动发现 21 个技能
- Usage Tracker + Hot Reload + Skill Improver v2.0
- 新增 5 个 Git/System 技能（git_merge, git_stash_pop, disk_usage, network_diag, env_check）

1.2.0 - Week 13 完成（76 命令，86% 覆盖率）
- 10 个新技能：debug_enhanced, batch_run, code_review, quick_fix, memory_review, memory_search, memory_cleanup, web_scraper, stuck_help, simplify
- YAML front matter 标准化

1.1.0 - Week 12 完成（66 命令）
- 核心技能：skillify (full/lite), verify_task (auto/manual), update_config (runtime/persistent)

1.0.0 - Week 11 完成（63 命令，core 100%）
- MCP 内置服务（Filesystem 8 + GitHub 5）
- 自动记忆系统
- 专业 Agent 系统（Orchestrator + Explore/Plan/Verify）
- 配置化 + 可观测性 + 审计
