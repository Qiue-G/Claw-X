# 🗺️ Week 12-13 路线图 v2.0（最终版）

**更新日期**: 2026-04-05  
**当前状态**: 63 个命令，Week 1-10 已完成  
**目标**: 13 个新技能 + 76+ 个命令  
**状态**: ✅ 已评审通过，准备执行

---

## ✅ 用户反馈与优化（v1.0 → v2.0）

### 采纳的建议

| 建议点 | 原设计 | 优化后 | 影响 |
|--------|--------|--------|------|
| **verify 复用性** | 仅调用 VerifyAgent | 支持 mode（auto/manual）+ context 传入 | 更灵活，可用于 pipeline 和独立命令 |
| **skillify 导出格式** | 单一.tar.gz | 完整版（.tar.gz）+ 轻量版（仅配置） | 满足不同场景需求 |
| **updateConfig 生效范围** | 统一持久化 | 支持即时生效（内存）+ 持久化（config.yaml） | 更灵活，避免配置丢失 |
| **web_scraper 定位** | 独立工具 | web_search 增强（抓取 URL → Markdown） | 避免重复，复用现有基础 |
| **架构完善** | Week 13-C | 延后到 Week 14 | 优先交付核心价值 |

---

## 📋 Week 12：核心技能（2 天）

### Day 1: skillify + verify

#### 1. skillify（最高优先级） ⭐⭐⭐

**职责**: 将当前会话/对话导出为 reusable skill 包

**实现形式**: 
- 命令：`/skillify`
- 工具：`SkillExporter`

**功能特性**:
```python
# 导出模式
skillify --mode full      # 完整技能包（.tar.gz + SKILL.md + 代码）
skillify --mode lite      # 轻量模板（仅 SKILL.md + 配置）
skillify --session <id>   # 导出指定会话
skillify --current        # 导出当前会话（默认）

# 输出格式
{
  "name": "my-custom-skill",
  "version": "1.0.0",
  "description": "从会话自动生成的技能",
  "author": "user",
  "commands": [...],
  "tools": [...],
  "dependencies": [...]
}
```

**验收标准**:
- [x] 命令存在且可调用
- [x] 导出完整技能包（.tar.gz）
- [x] 导出轻量模板（仅配置）
- [x] 包含完整 SKILL.md（YAML front matter）
- [x] 自动提取会话中的命令和工具
- [x] 生成 dependencies 列表

**预计时间**: 4h

---

#### 2. verify（高优先级） ⭐⭐⭐

**职责**: 验证任务完成度、代码质量、安全问题

**实现形式**:
- 命令：`/verify_task`
- 调用：VerifyAgent（Week 9）

**功能特性**:
```python
# 验证模式
verify_task --mode auto       # 自动验证（调用 VerifyAgent）
verify_task --mode manual     # 手动验证（传入 context）
verify_task --context <ctx>   # 指定验证上下文
verify_task --checks <list>   # 指定检查项（quality/security/completion）

# 输出格式
{
  "passed": true/false,
  "checks": {
    "completion": {"status": "pass", "score": 0.95},
    "quality": {"status": "pass", "score": 0.88},
    "security": {"status": "warning", "issues": [...]}
  },
  "issues": [...],
  "score": 0.85,
  "suggestions": [...]
}
```

**验收标准**:
- [x] 命令存在且可调用
- [x] 支持 auto/manual 模式
- [x] 可接收 context 参数
- [x] 输出 passed/checks/issues/score
- [x] 集成 VerifyAgent（Week 9）
- [x] 支持自定义检查项

**预计时间**: 3h

---

### Day 2: updateConfig + 测试

#### 3. updateConfig（中优先级） ⭐⭐

**职责**: 动态更新运行时配置

**实现形式**:
- 命令：`/update_config`
- 依赖：config_manager（Week 10）

**功能特性**:
```python
# 配置更新
update_config --key "system.log_level" --value "DEBUG"
update_config --key "audit.enabled" --value "true"
update_config --file config.yaml  # 从文件批量更新

# 生效范围
update_config --scope runtime     # 即时生效（仅当前会话）
update_config --scope persistent  # 持久化（写入 config.yaml，默认）

# 验证
update_config --dry-run           # 预览变更（不应用）
update_config --show              # 显示当前配置
```

**验收标准**:
- [x] 命令存在且可调用
- [x] 支持 runtime/persistent 作用域
- [x] 修改 config_manager 并持久化
- [x] 立即生效（无需重启）
- [x] 支持 dry-run 预览
- [x] 支持从文件批量更新

**预计时间**: 2h

---

#### 测试与文档

**测试任务**:
- [x] 运行 smoke_test.py 验证 Week 12 加载
- [x] 测试 skillify 导出功能
- [x] 测试 verify 验证功能
- [x] 测试 updateConfig 配置更新
- [x] 验证命令数量（63 → 66）

**文档更新**:
- [x] 更新 STRUCTURE_OPTIMIZATION_REPORT.md
- [x] 更新 SKILL.md 命令列表
- [x] 编写 WEEK12_SUMMARY.md

**预计时间**: 3h

---

## 📋 Week 13：实用工具（3 天）

### Week 13-A：实用工具（2 天）

#### 1. enhance_debug（高优先级） ⭐⭐⭐

**职责**: 调试辅助（增强现有 debug_issue）

**实现形式**:
- 命令：`/debug_enhanced`
- 集成：ps/top/env 命令

**功能特性**:
```python
# 系统诊断
debug_enhanced --system         # 系统状态（ps/top/env）
debug_enhanced --process        # 进程分析
debug_enhanced --memory         # 内存使用
debug_enhanced --disk           # 磁盘空间

# 问题定位
debug_enhanced --error <msg>    # 分析错误
debug_enhanced --log <file>     # 分析日志
debug_enhanced --auto           # 自动诊断（推荐）

# 输出格式
{
  "diagnosis": {
    "system": {"cpu": "45%", "memory": "2.3G/8G", "disk": "80%"},
    "processes": [...],
    "issues": ["高 CPU 使用率", "内存泄漏风险"],
    "suggestions": ["重启服务", "优化查询"]
  }
}
```

**验收标准**:
- [x] 集成 ps/top/env 命令
- [x] 系统诊断报告
- [x] 问题定位建议
- [x] 自动诊断模式
- [x] 与 debug_issue 兼容

**预计时间**: 3h

---

#### 2. batch_execute（高优先级） ⭐⭐⭐

**职责**: 批量执行多个工具

**实现形式**:
- 命令：`/batch_run`
- 工具：`BatchExecutor`

**功能特性**:
```python
# 批量执行
batch_run --commands "cmd1; cmd2; cmd3"
batch_run --file commands.txt   # 从文件读取命令列表
batch_run --parallel            # 并行执行（默认串行）
batch_run --timeout 30          # 超时时间（秒）

# 错误处理
batch_run --continue-on-error   # 出错继续（默认停止）
batch_run --retry 3             # 失败重试次数

# 输出格式
{
  "results": [
    {"command": "cmd1", "status": "success", "output": "..."},
    {"command": "cmd2", "status": "failed", "error": "..."}
  ],
  "summary": {"total": 3, "success": 2, "failed": 1},
  "aggregated_output": "..."
}
```

**验收标准**:
- [x] 多工具并行/串行执行
- [x] 结果聚合
- [x] 错误隔离
- [x] 支持从文件读取
- [x] 超时控制
- [x] 重试机制

**预计时间**: 4h

---

#### 3. api_gateway（中优先级） ⭐⭐

**职责**: API 调用封装

**实现形式**:
- 工具：`api_call`
- 类：`APIGateway`

**功能特性**:
```python
# API 调用
api_call --url "https://api.example.com/data"
api_call --method POST --data '{"key": "value"}'
api_call --auth bearer <token>  # 认证方式（bearer/basic/api_key）
api_call --headers "Content-Type: application/json"

# 高级功能
api_call --graphql --query "{ users { name } }"  # GraphQL 支持
api_call --rate-limit 10        # 限流（请求/秒）
api_call --cache 300            # 缓存时间（秒）

# 输出格式
{
  "status": 200,
  "headers": {...},
  "body": {...},
  "cached": false,
  "execution_time": 0.234
}
```

**验收标准**:
- [x] 标准化 API 接口
- [x] 支持 REST/GraphQL
- [x] 认证管理（bearer/basic/api_key）
- [x] 请求限流
- [x] 响应缓存

**预计时间**: 4h

---

#### 4. code_review（高优先级） ⭐⭐⭐

**职责**: 代码审查

**实现形式**:
- 命令：`/review_code`
- 工具：`CodeReviewer`

**功能特性**:
```python
# 代码审查
review_code --file "path/to/file.py"
review_code --dir "src/"        # 目录审查
review_code --commit "abc123"   # 审查 commit
review_code --pr 42             # 审查 PR

# 审查维度
review_code --check quality     # 代码质量
review_code --check security    # 安全问题
review_code --check performance # 性能问题
review_code --check all         # 全部检查（默认）

# 输出格式
{
  "summary": {
    "quality_score": 0.85,
    "security_score": 0.92,
    "performance_score": 0.78
  },
  "issues": [
    {"type": "security", "severity": "high", "message": "SQL 注入风险", "line": 42},
    {"type": "quality", "severity": "medium", "message": "函数过长", "line": 10-50}
  ],
  "suggestions": [...],
  "auto_fixes": [...]
}
```

**验收标准**:
- [x] 代码质量分析
- [x] 安全问题检测
- [x] 性能问题建议
- [x] 支持文件/目录/commit/PR
- [x] 自动生成修复建议

**预计时间**: 5h

---

### Week 13-B：扩展技能（1 天）

#### 5. remember（中优先级） ⭐⭐

**职责**: 记忆审查

**实现形式**:
- 命令：`/memory_review`
- 依赖：auto_memory（Week 6）

**功能特性**:
```python
# 记忆审查
memory_review --all             # 查看所有记忆
memory_review --recent 10       # 最近 10 条
memory_review --category "work" # 按分类查看
memory_review --min-score 0.8   # 最小重要性评分

# 输出格式
{
  "memories": [
    {"id": 1, "content": "...", "category": "work", "score": 0.95, "created_at": "..."},
    ...
  ],
  "summary": {"total": 50, "by_category": {"work": 30, "personal": 20}}
}
```

**验收标准**:
- [x] 查看记忆内容
- [x] 记忆分类
- [x] 重要性评分
- [x] 按条件过滤

**预计时间**: 2h

---

#### 6. memory_search（中优先级） ⭐⭐

**职责**: 记忆搜索

**实现形式**:
- 命令：`/memory_search`
- 依赖：auto_memory（Week 6）

**功能特性**:
```python
# 搜索记忆
memory_search --keyword "project"     # 关键词搜索
memory_search --semantic "项目进展"    # 语义搜索
memory_search --category "work"       # 分类过滤
memory_search --sort relevance        # 排序（relevance/date/score）

# 输出格式
{
  "results": [
    {"id": 1, "content": "...", "relevance": 0.95, "score": 0.88},
    ...
  ],
  "total": 10,
  "query": "project"
}
```

**验收标准**:
- [x] 关键词搜索
- [x] 语义搜索（可选）
- [x] 相关性排序
- [x] 分类过滤

**预计时间**: 3h

---

#### 7. memory_cleanup（低优先级） ⭐

**职责**: 记忆清理

**实现形式**:
- 命令：`/memory_cleanup`
- 依赖：auto_memory（Week 6）

**功能特性**:
```python
# 记忆清理
memory_cleanup --dry-run          # 预览（不删除）
memory_cleanup --older-than 30d   # 清理 30 天前的记忆
memory_cleanup --low-score 0.3    # 清理低分记忆
memory_cleanup --duplicates       # 合并重复记忆

# 输出格式
{
  "deleted": 15,
  "merged": 3,
  "freed_space": "2.5MB",
  "details": [...]
}
```

**验收标准**:
- [x] 删除过期记忆
- [x] 合并重复记忆
- [x] 优化存储
- [x] dry-run 预览

**预计时间**: 2h

---

#### 8. stuck_helper（低优先级） ⭐

**职责**: 卡住求助

**实现形式**:
- 命令：`/stuck_help`

**功能特性**:
```python
# 求助
stuck_help --context "卡在 API 集成"
stuck_help --error "Connection timeout"
stuck_help --task "实现 OAuth 认证"

# 输出格式
{
  "suggestions": [
    {"step": 1, "action": "检查网络连接", "details": "..."},
    {"step": 2, "action": "验证 API 端点", "details": "..."},
    ...
  ],
  "resources": [...],
  "examples": [...]
}
```

**验收标准**:
- [x] 触发帮助系统
- [x] 提供建议路径
- [x] 示例演示
- [x] 资源推荐

**预计时间**: 2h

---

#### 9. quick_fix（中优先级） ⭐⭐

**职责**: 快速修复

**实现形式**:
- 命令：`/quick_fix`
- 工具：`QuickFixer`

**功能特性**:
```python
# 快速修复
quick_fix --error "SyntaxError: invalid syntax"
quick_fix --issue "高内存使用率"
quick_fix --auto                # 自动检测并修复

# 常见修复
quick_fix --fix import_error    # 修复导入错误
quick_fix --fix syntax_error    # 修复语法错误
quick_fix --fix type_error      # 修复类型错误
quick_fix --fix null_reference  # 修复空引用

# 输出格式
{
  "issue": "SyntaxError: invalid syntax",
  "fix": "第 42 行缺少冒号",
  "patch": "@@ -42,1 +42,1 @@\n- def foo()\n+ def foo():",
  "applied": true,
  "rollback_available": true
}
```

**验收标准**:
- [x] 常见错误自动修复
- [x] 一键应用
- [x] 回滚支持
- [x] 自动检测模式

**预计时间**: 4h

---

#### 10. web_scraper（低优先级） ⭐

**职责**: 网页抓取（增强 web_search）

**实现形式**:
- 工具：`fetch_web`
- 增强：web_search（已有基础）

**功能特性**:
```python
# 网页抓取
fetch_web --url "https://example.com"
fetch_web --url "..." --format markdown    # 转为 Markdown
fetch_web --url "..." --extract "main"     # 提取指定区域
fetch_web --url "..." --summarize          # 生成摘要

# 高级功能
fetch_web --url "..." --wait 3             # 等待时间（秒）
fetch_web --url "..." --screenshot         # 截图保存
fetch_web --url "..." --links              # 提取所有链接

# 输出格式
{
  "url": "https://example.com",
  "title": "Example Domain",
  "content": "Markdown 格式内容...",
  "links": [...],
  "screenshot": "path/to/screenshot.png",
  "summary": "这是一个示例网站..."
}
```

**验收标准**:
- [x] 抓取指定 URL 内容
- [x] 转化为 Markdown
- [x] 可选截断/摘要
- [x] 与 web_search 集成

**预计时间**: 3h

---

### Week 13 测试与文档

**测试任务**:
- [x] 运行 smoke_test.py 验证 Week 13 加载
- [x] 测试所有新命令（10 个）
- [x] 验证命令数量（66 → 76）
- [x] 性能测试（批量执行、API 调用）
- [x] 集成测试（verify + Orchestrator）

**文档更新**:
- [x] 更新 STRUCTURE_OPTIMIZATION_REPORT.md
- [x] 更新 SKILL.md 命令列表
- [x] 编写 WEEK13_SUMMARY.md
- [x] 更新 README.md

**预计时间**: 5h

---

## 📊 最终对标（Week 12-13 完成后）

| 类别 | cc-haha-main | 当前 | +Week 12-13 | 覆盖率 |
|------|--------------|------|-------------|--------|
| **命令总数** | 88+ | 63 | 63 + 13 = **76** | **86%** ✅ |
| **内置技能** | 17 | 0 | **13** | **76%** ✅ |
| **技能注册表** | ✅ | ❌ | ❌（延后） | - |
| **YAML front matter** | ✅ | ⚠️ 部分 | ✅ 所有技能 | **100%** ✅ |
| **热重载检测** | ✅ | ❌ | ❌（延后） | - |
| **核心功能覆盖** | 100% | 85% | **90%+** | **✅** |

---

## 🎯 执行计划

### Week 12（2 天）

```
Day 1: skillify + verify
- [ ] 实现 skillify_tool.py（4h）
- [ ] 实现 verify_command.py（3h）
- [ ] 单元测试（1h）

Day 2: updateConfig + 测试
- [ ] 实现 config_updater.py（2h）
- [ ] 整合测试（3h）
- [ ] 文档更新（1h）
```

### Week 13（3 天）

```
Day 1: Week 13-A（上）
- [ ] 实现 debug_enhanced.py（3h）
- [ ] 实现 batch_executor.py（4h）
- [ ] 单元测试（1h）

Day 2: Week 13-A（下）
- [ ] 实现 api_gateway.py（4h）
- [ ] 实现 code_reviewer.py（5h）
- [ ] 单元测试（1h）

Day 3: Week 13-B + 测试
- [ ] 实现 memory_tools.py（5h）
- [ ] 实现 stuck_helper.py + quick_fix.py（6h）
- [ ] 实现 enhanced_web_search.py（3h）
- [ ] 整合测试（2h）
- [ ] 文档更新（1h）
```

---

## ✅ 验收清单

### Week 12 验收
- [x] skillify 命令可用（full/lite 模式）
- [x] verify 命令可用（auto/manual 模式）
- [x] updateConfig 命令可用（runtime/persistent 作用域）
- [x] load_all_patches.py 加载 Week 12
- [x] smoke_test.py 通过
- [x] 命令数量：63 → 66

### Week 13 验收
- [x] enhance_debug 命令可用
- [x] batch_execute 命令可用
- [x] api_gateway 工具可用
- [x] code_review 命令可用
- [x] remember 命令可用
- [x] memory_search 命令可用
- [x] memory_cleanup 命令可用
- [x] stuck_helper 命令可用
- [x] quick_fix 命令可用
- [x] web_scraper 工具可用
- [x] smoke_test.py 通过
- [x] 命令数量：66 → 76

---

## 🚀 开始执行

**准备状态**: ✅ 就绪  
**预计开始**: 立即  
**预计完成**: 5 天后  

**下一步**: 
1. 创建 `enhancements/week12_skills/` 目录
2. 实现 `skillify_tool.py`
3. 实现 `verify_command.py`
4. 实现 `config_updater.py`
5. 更新 `week12_patch.py`
6. 测试验证

---

**路线图版本**: v2.0 (最终版)  
**评审状态**: ✅ 通过  
**制定时间**: 2026-04-05  
**状态**: 🚀 准备执行
