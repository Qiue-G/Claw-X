# ClawX 定期检验机制

**目的**: 确保文档与实际代码保持同步，及时发现并修复不一致问题。

---

## 📅 检验频率

- **每周检验**: 每周日 23:00 自动运行
- **版本发布前**: 每次发布新版本前必须运行
- **文档更新后**: 更新文档后建议运行验证

---

## 🔧 检验方式

### 方式 1: 手动运行（推荐）

```bash
cd /home/qiu/Git\ -project/claw-x/.openclaw/skills/clawx_assistant
python3 verify_all_weeks_v2.py
```

**输出**:
- 终端显示完整报告
- 生成 `WEEKS_IMPLEMENTATION_REPORT.md`

### 方式 2: Shell 脚本

```bash
cd /home/qiu/Git\ -project/claw-x/.openclaw/skills/clawx_assistant
./scripts/weekly_verification.sh
```

**输出**:
- 终端显示摘要
- 生成带时间戳的报告：`WEEKLY_VERIFICATION_YYYY-MM-DD_HH-MM-SS.md`

### 方式 3: Cron 自动运行（可选）

编辑 crontab:
```bash
crontab -e
```

添加任务:
```bash
# 每周日 23:00 运行检验
0 23 * * 0 cd /home/qiu/Git\ -project/claw-x/.openclaw/skills/clawx_assistant && ./scripts/weekly_verification.sh
```

---

## 📊 检验内容

### 1. Week 实现状态

- ✅ 扫描所有 Week 目录
- ✅ 检查补丁文件
- ✅ 统计文件数量
- ✅ 识别核心模块

### 2. 核心组件检查

- ✅ `core/` 目录组件
- ✅ CLI 入口文件
- ✅ 主集成入口

### 3. 实现类型分类

- ✅ Patch 模式（enhancements/week{N}_*/）
- ✅ 直接实现（week{N}_*.py）
- ✅ Core 组件（core/*.py）

### 4. 统计报告

- ✅ 总实现率
- ✅ 分阶段统计
- ✅ 未实现 Week 列表

---

## 📝 检验报告

### 生成文件

1. **WEEKS_IMPLEMENTATION_REPORT.md**
   - 自动化检验原始报告
   - 包含每个 Week 的详细信息

2. **WEEKLY_VERIFICATION_YYYY-MM-DD_HH-MM-SS.md**
   - 带时间戳的检验报告
   - 便于历史对比

### 报告内容

```markdown
# ClawX 全 Week 实现状态检验报告

**生成时间**: 2026-04-06 HH:MM:SS
**ClawX 目录**: /path/to/clawx_assistant

## 📊 Week 实现状态总览

| Week | 状态 | 实现类型 | 文件数 | 核心模块 |
|------|------|----------|--------|----------|
| Week  1 | ✅ implemented | 直接实现 |  1 | week1_optimizations |
| ...

## 🔍 各 Week 详细信息

### Week 1
- **状态**: ✅ implemented
- **实现类型**: 直接实现
- **文件列表**: ...

## 🏗️ 核心组件检查

| 组件 | 说明 | 状态 |
|------|------|------|
| core/context.py | 统一协议层 | ✅ 存在 |
| ...

## 📝 总结

- **已实现**: X/22 个 Week
- **部分实现**: Y/22 个 Week
- **未实现**: Z/22 个 Week
```

---

## 🔄 更新文档流程

### 1. 运行检验脚本

```bash
python3 verify_all_weeks_v2.py
```

### 2. 对比历史报告

```bash
# 查看上次报告
cat WEEKS_IMPLEMENTATION_REPORT.md

# 对比变化
diff -u WEEKS_IMPLEMENTATION_REPORT.md WEEKLY_VERIFICATION_*.md
```

### 3. 更新核心文档

根据检验结果更新以下文档：

#### PROJECT_CONTEXT_PROMPT.md
- ✅ 更新周次进度表格
- ✅ 更新代码规模分布
- ✅ 更新命令分布
- ✅ 更新版本历史

#### README.md
- ✅ 更新 Week 实现统计
- ✅ 更新分阶段统计

#### SKILL.md
- ✅ 更新 Week 实现统计

#### CLAWX_VS_CCAHA_COMPARISON.md
- ✅ 更新 Week 实现统计

#### WEEKS_FULL_IMPLEMENTATION_REPORT.md
- ✅ 添加新的检验结果
- ✅ 更新未实现 Week 说明

### 4. 提交变更

```bash
git add *.md
git commit -m "docs: 更新 Week 实现状态（$(date +%Y-%m-%d)）"
```

---

## ⚠️ 异常处理

### 问题 1: 检验脚本运行失败

**原因**: Python 环境问题或文件权限

**解决**:
```bash
# 检查 Python 版本
python3 --version

# 检查文件权限
chmod +x verify_all_weeks_v2.py

# 重新运行
python3 verify_all_weeks_v2.py
```

### 问题 2: 报告与预期不符

**原因**: 代码已更新但文档未同步

**解决**:
1. 检查最近代码变更
2. 确认新实现是否已添加
3. 手动更新相关文档
4. 重新运行检验脚本验证

### 问题 3: 发现未记录的 Week

**原因**: 新实现未更新文档

**解决**:
1. 记录新 Week 的详细信息
2. 更新 WEEKS_FULL_IMPLEMENTATION_REPORT.md
3. 同步到所有相关文档
4. 提交变更

---

## 📈 历史趋势分析

### 实现率趋势

```bash
# 提取历史数据
grep "已实现.*个 Week" WEEKLY_VERIFICATION_*.md

# 绘制趋势图（可选）
python3 scripts/plot_trend.py
```

### 常见问题统计

| 问题类型 | 出现次数 | 最后出现时间 |
|----------|----------|--------------|
| 文档未同步 | X | YYYY-MM-DD |
| 实现缺失 | Y | YYYY-MM-DD |
| 检验失败 | Z | YYYY-MM-DD |

---

## 🎯 最佳实践

### 1. 定期运行

- ✅ 每周运行一次
- ✅ 版本发布前必须运行
- ✅ 重大变更后建议运行

### 2. 及时更新

- ✅ 发现不一致立即更新
- ✅ 更新后重新检验
- ✅ 保留历史报告

### 3. 文档管理

- ✅ 使用统一格式
- ✅ 包含时间戳
- ✅ 保留历史记录

### 4. 团队协作

- ✅ 共享检验报告
- ✅ 明确责任分工
- ✅ 定期审查文档

---

## 📚 相关文档

- [WEEKS_FULL_IMPLEMENTATION_REPORT.md](./WEEKS_FULL_IMPLEMENTATION_REPORT.md) - 综合状态报告
- [WEEK_STATUS_INVESTIGATION.md](./WEEK_STATUS_INVESTIGATION.md) - Week 状态调查
- [verify_all_weeks_v2.py](./verify_all_weeks_v2.py) - 检验脚本源码

---

**最后更新**: 2026-04-06  
**维护者**: ClawX Team  
**版本**: v1.0
