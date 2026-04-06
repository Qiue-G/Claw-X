# Week 6 增强模块（原始开发版本）

**注意**: 此目录为**开发历史存档**，**不用于生产环境**。

---

## 📌 说明

- ✅ **内容**: Week 6 功能实现（7 个新工具 + MCP 客户端 MVP + 自动记忆系统）
- ⚠️ **版本差异**: 此目录版本**早于** `.openclaw/skills/clawx_assistant/enhancements/week6_enhancements/`，包含以下问题：
  - ❌ `mcp_client` 导入路径不正确（相对导入失败）
  - ❌ `auto_memory` 接口使用旧版本（`inject_memories_to_context` 已废弃）
  - ⚠️ 未修复只读文件系统问题（`~/.openclaw` 权限）
- ✅ **修复版本**: `.openclaw/` 下的版本已解决上述所有问题
- 📚 **保留价值**: 对比修复前/后的差异，理解集成挑战

---

## 📂 主要文件

| 文件 | 说明 | 状态 |
|------|------|------|
| `week6_additional_tools.py` | 7 个新工具（docker_ps, docker_logs, nslookup, netstat, xargs, tar, kill） | ✅ |
| `mcp_client.py` | MCP 客户端实现（13 内置工具） | ⚠️ 导入路径需修复 |
| `auto_memory.py` | 自动记忆系统（三级存储 + 注入） | ⚠️ 接口已变更 |
| `week6_patch.py` | 补丁注入器 | ⚠️ 需 `command_system` 注册路径修复 |
| `test_week6_comprehensive.py` | 集成测试 | ⚠️ 依赖修复后的版本 |

---

## 🔧 关键修复点（集成版本）

`.openclaw/skills/clawx_assistant/enhancements/week6_enhancements/week6_patch.py` 修复：

1. **命令注册**:
   ```python
   # 错误写法（原始）
   self.commands['xxx'] = command_func
   
   # 正确写法（集成）
   self.command_system.register_command(name='xxx', handler=command_func, ...)
   ```

2. **MCP 导入**:
   - 使用绝对导入 + `sys.path` 管理
   - 从 `lib.mcp_client` 而非相对路径导入

3. **自动记忆初始化**:
   ```python
   # 修复前：传入 storage_dir 参数冲突
   AutoMemorySystem(agent_name, storage_dir)
   
   # 修复后：只传 agent_name，内部使用 OPENCLAW_DATA_DIR
   AutoMemorySystem(agent_name)
   ```

---

## 🚫 为什么不直接使用？

系统实际运行时，`load_all_patches.py` 会从以下路径加载：

```
.openclaw/skills/clawx_assistant/enhancements/week6_enhancements/
```

**原因**:
1. ✅ 该路径版本已修复所有导入和初始化问题
2. ✅ 与 Week 5/7/9/10 补丁兼容性已验证
3. ✅ 通过 `lib/` 目录统一依赖管理

---

**创建时间**: 2026-04-04  
**版本**: Week 6 原始开发版（需修复）  
**状态**: ⚠️ 仅供对比与历史存档
