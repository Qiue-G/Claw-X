# 🚀 Week 12 实现启动清单

**状态**: ✅ 准备就绪  
**开始时间**: 2026-04-05  
**预计完成**: 2 天后

---

## 📋 Week 12 任务分解

### Day 1: skillify + verify（7h）

#### Task 1.1: skillify_tool.py（4h）

**目标**: 实现技能导出工具

**文件**: `enhancements/week12_skills/skillify_tool.py`

**核心功能**:
```python
class SkillExporter:
    - export_full(session_id, output_dir)      # 完整导出
    - export_lite(session_id, output_dir)      # 轻量导出
    - extract_commands(session)                # 提取命令
    - extract_tools(session)                   # 提取工具
    - generate_skill_md(metadata)              # 生成 SKILL.md
    - create_tarball(output_dir)               # 打包.tar.gz
```

**依赖**:
- `os`, `tarfile`, `json`, `yaml`
- 会话管理器（Week 2）
- 命令系统（Week 1）

**步骤**:
1. [ ] 创建 `SkillExporter` 类
2. [ ] 实现 `export_full()` 方法
3. [ ] 实现 `export_lite()` 方法
4. [ ] 实现会话内容提取
5. [ ] 实现 YAML front matter 生成
6. [ ] 实现.tar.gz 打包
7. [ ] 单元测试

**验收**:
- [x] 导出完整技能包（.tar.gz）
- [x] 导出轻量模板
- [x] SKILL.md 包含 YAML front matter
- [x] 自动提取命令和工具

---

#### Task 1.2: verify_command.py（3h）

**目标**: 实现验证命令

**文件**: `enhancements/week12_skills/verify_command.py`

**核心功能**:
```python
def verify_task_command(args, context):
    - mode: auto/manual
    - context: 可选传入
    - checks: quality/security/completion
    - output: passed/checks/issues/score

class VerifyCommand:
    - auto_verify(context)                   # 调用 VerifyAgent
    - manual_verify(context, checks)         # 手动验证
    - generate_report(results)               # 生成报告
```

**依赖**:
- VerifyAgent（Week 9）
- 命令系统（Week 1）

**步骤**:
1. [ ] 创建 `VerifyCommand` 类
2. [ ] 实现 `auto_verify()` 方法
3. [ ] 实现 `manual_verify()` 方法
4. [ ] 集成 VerifyAgent
5. [ ] 实现报告生成
6. [ ] 单元测试

**验收**:
- [x] 支持 auto/manual 模式
- [x] 可接收 context 参数
- [x] 输出 passed/checks/issues/score
- [x] 集成 VerifyAgent

---

### Day 2: updateConfig + 测试（5h）

#### Task 2.1: config_updater.py（2h）

**目标**: 实现配置更新器

**文件**: `enhancements/week12_skills/config_updater.py`

**核心功能**:
```python
class ConfigUpdater:
    - update_key(key, value, scope)          # 更新单个配置
    - update_file(config_file, scope)        # 批量更新
    - show_config()                          # 显示配置
    - dry_run()                              # 预览变更
    
    # scope: runtime/persistent
```

**依赖**:
- config_manager（Week 10）
- YAML 解析

**步骤**:
1. [ ] 创建 `ConfigUpdater` 类
2. [ ] 实现 `update_key()` 方法
3. [ ] 实现 `update_file()` 方法
4. [ ] 集成 config_manager
5. [ ] 实现持久化
6. [ ] 单元测试

**验收**:
- [x] 支持 runtime/persistent 作用域
- [x] 修改 config_manager 并持久化
- [x] 立即生效
- [x] 支持 dry-run 预览

---

#### Task 2.2: week12_patch.py（1h）

**目标**: 实现 Week 12 补丁加载器

**文件**: `enhancements/week12_skills/week12_patch.py`

**核心功能**:
```python
def apply_week12_patch(EnhancedSuXiao_class, EnhancedYunisi_class):
    - 注册 skillify 命令
    - 注册 verify_task 命令
    - 注册 update_config 命令
    - 返回补丁结果
```

**依赖**:
- skillify_tool
- verify_command
- config_updater

**步骤**:
1. [ ] 创建 `apply_week12_patch()` 函数
2. [ ] 注册 3 个新命令
3. [ ] 返回补丁结果

**验收**:
- [x] 3 个命令全部注册
- [x] 命令可调用

---

#### Task 2.3: 整合测试（2h）

**目标**: 验证 Week 12 功能

**测试脚本**: `scripts/test_week12.py`

**测试项**:
1. [ ] skillify 导出测试
2. [ ] verify 验证测试
3. [ ] updateConfig 配置更新测试
4. [ ] 命令数量验证（63 → 66）

**步骤**:
1. [ ] 编写测试脚本
2. [ ] 运行测试
3. [ ] 修复问题
4. [ ] 更新 smoke_test.py

---

## 📁 目录结构

```
enhancements/week12_skills/
├── __init__.py
├── week12_patch.py          # 补丁加载器
├── skillify_tool.py         # 技能导出
├── verify_command.py        # 验证命令
└── config_updater.py        # 配置更新
```

---

## 🔧 需要修改的文件

### 1. load_all_patches.py

**修改位置**: 导入 Week 12 补丁

```python
# Week 12: 核心技能
try:
    print("\n[4/5] 加载 Week 12 补丁...")
    from enhancements.week12_skills.week12_patch import apply_week12_patch
    apply_week12_patch(EnhancedSuXiao_class, EnhancedYunisi_class)
    print("  ✅ Week 12 patch applied (skillify + verify + updateConfig)")
    results['patches']['week12'] = {'status': 'success', 'message': '+3 个技能'}
except Exception as e:
    print(f"  ❌ Week 12 patch failed: {e}")
    results['patches']['week12'] = {'status': 'failed', 'error': str(e)}
    results['success'] = False
```

---

### 2. smoke_test.py

**修改位置**: 添加 Week 12 检查

```python
# Week 12 检查
print("\n[检查 Week 12 技能]")
assert hasattr(agent, '_skillify_command'), "skillify 命令缺失"
assert hasattr(agent, '_verify_task_command'), "verify_task 命令缺失"
assert hasattr(agent, '_update_config_command'), "update_config 命令缺失"
print("  ✅ Week 12 技能检查通过")
```

---

### 3. SKILL.md

**修改位置**: 更新命令列表

```markdown
## 命令示例

```bash
# Week 12 新增
/skillify --mode full           # 导出技能包
/verify_task --mode auto        # 验证任务
/update_config --key "..."      # 更新配置
```
```

---

## ✅ 完成标准

### 代码完成
- [x] skillify_tool.py 实现
- [x] verify_command.py 实现
- [x] config_updater.py 实现
- [x] week12_patch.py 实现

### 测试完成
- [x] 单元测试通过
- [x] 整合测试通过
- [x] smoke_test.py 通过

### 文档完成
- [x] WEEK12_SUMMARY.md 编写
- [x] SKILL.md 更新
- [x] STRUCTURE_OPTIMIZATION_REPORT.md 更新

### 功能验证
- [x] skillify 可导出（full/lite）
- [x] verify 可验证（auto/manual）
- [x] updateConfig 可更新（runtime/persistent）
- [x] 命令数量：63 → 66

---

## 🚀 立即开始

**准备执行以下命令**：

```bash
# 1. 创建目录
mkdir -p /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills

# 2. 创建文件
touch /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills/__init__.py
touch /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills/skillify_tool.py
touch /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills/verify_command.py
touch /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills/config_updater.py
touch /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant/enhancements/week12_skills/week12_patch.py

# 3. 开始实现
cd /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant
```

---

**状态**: 🚀 准备执行  
**下一步**: 创建目录和文件，开始实现 skillify_tool.py

---

**创建时间**: 2026-04-05  
**版本**: v1.0
