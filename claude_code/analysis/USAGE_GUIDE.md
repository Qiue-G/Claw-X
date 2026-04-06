# ClawX AI 助手使用指南 - 苏晓和尤妮丝

## 🎯 快速开始

### 1. 启动 AI 助手

```bash
cd "/home/qiu/Git -project/claw-x/claude_code/analysis"
python3 clawx_integration.py
```

### 2. 基本命令

```
>>> help              # 查看帮助信息
>>> status            # 查看系统状态和进化等级
>>> evolve            # 进化助手（提升等级）
>>> report            # 查看进化报告
>>> exit              # 退出程序

>>> suxiao <查询>     # 使用苏晓处理（技术类问题）
>>> yunisi <查询>     # 使用尤妮丝处理（创意类问题）
>>> <直接输入>        # 自动选择合适的助手
```

## 📋 使用示例

### 苏晓（技术专家）

```bash
>>> suxiao 帮我分析这段 Python 代码的性能问题
【技术分析·初学者 Lv.1】代码分析完成：检测到 Python 代码，包含 50 个词汇，语法结构正常

>>> suxiao 系统状态
【技术分析·初学者 Lv.1】系统状态：CPU 使用率正常，内存充足，磁盘空间良好

>>> suxiao 调试这个 bug
【技术分析·进阶者 Lv.2】调试分析：建议检查变量初始化和边界条件处理
```

### 尤妮丝（创意专家）

```bash
>>> yunisi 设计一个优雅的用户界面
【创意·进阶者 Lv.2】✨ 嗨！我是尤妮丝～ 设计方案已生成：基于需求'设计一个优雅的用户界面'，采用现代 UI 设计原则，注重用户体验呢～

>>> yunisi 帮我想一个产品创意
【创意·专家 Lv.3】✨ 嗨！我是尤妮丝～ 创意构思完成：提供了 5 个创新方案，涵盖功能、设计和用户体验呢～
```

### 自动选择

```bash
>>> 帮我优化代码性能
【技术分析·初学者 Lv.1】性能分析完成：系统响应时间良好，内存使用正常

>>> 设计一个创意方案
【创意·初学者 Lv.1】✨ 嗨！我是尤妮丝～ 设计方案已生成呢～
```

## 🔮 自动进化系统

### 进化机制

AI 助手会根据使用次数自动提升等级：

| 等级 | 名称 | 所需经验值 | 能力加成 |
|------|------|------------|----------|
| Lv.1 | 初学者 | 0-9 | 1.0x |
| Lv.2 | 进阶者 | 10-49 | 1.2x |
| Lv.3 | 专家 | 50-99 | 1.5x |
| Lv.4 | 大师 | 100-499 | 2.0x |
| Lv.5 | 传奇 | 500+ | 3.0x |

### 进化方式

1. **自动进化**：每次使用都会积累经验值
2. **手动进化**：输入 `evolve` 命令立即进化
3. **成就系统**：解锁特殊成就获得额外加成

### 查看进化状态

```bash
>>> status

📊 系统状态：
  自动进化：✅ 已启用

  苏晓:
    状态：active
    工具数：5
    命令数：5
    当前等级：Lv.3 专家

  尤妮丝:
    状态：active
    工具数：5
    命令数：5
    当前等级：Lv.2 进阶者
```

### 进化报告

```bash
>>> report

📊 进化报告 (生成时间：2026-04-03T14:30:00)

  苏晓:
    总查询数：150
    常用工具：
      - code_analyzer: 50 次
      - system_monitor: 30 次
      - debug_assistant: 25 次

  尤妮丝:
    总查询数：120
    常用工具：
      - design_generator: 45 次
      - creative_brainstorm: 35 次
      - color_suggestor: 20 次
```

## 🛠️ 可用工具

### 苏晓的工具箱

1. **code_analyzer** - 代码分析
2. **performance_profiler** - 性能分析
3. **debug_assistant** - 调试助手
4. **system_monitor** - 系统监控
5. **knowledge_base** - 知识库

### 尤妮丝的工具箱

1. **design_generator** - 设计生成
2. **ux_analyzer** - UX 分析
3. **creative_brainstorm** - 创意头脑风暴
4. **color_suggestor** - 色彩建议
5. **knowledge_base** - 知识库

## 🎯 集成到 ClawX

### 方法 1：作为独立进程运行

```bash
# 后台运行 AI 助手
nohup python3 /home/qiu/Git -project/claw-x/claude_code/analysis/clawx_integration.py &
```

### 方法 2：通过 API 调用

创建 `clawx_api.py`：

```python
from clawx_integration import ClawXIntegration

clawx = ClawXIntegration()

# 处理消息
message = {
    'content': '帮我分析这段代码',
    'assistant': '苏晓'  # 可选，不指定则自动选择
}

result = clawx.handle_message(message)
print(result['result'])
```

### 方法 3：集成到 ClawX 配置

编辑 `.openclaw/openclaw.json`，添加自定义助手：

```json
{
  "agents": {
    "suxiao": {
      "name": "苏晓",
      "type": "technical",
      "script": "/home/qiu/Git -project/claw-x/claude_code/analysis/clawx_integration.py",
      "model": {
        "primary": "custom-custom8a/stepfun/step-3.5-flash:free"
      }
    },
    "yunisi": {
      "name": "尤妮丝",
      "type": "creative",
      "script": "/home/qiu/Git -project/claw-x/claude_code/analysis/clawx_integration.py",
      "model": {
        "primary": "custom-custom8a/stepfun/step-3.5-flash:free"
      }
    }
  }
}
```

## 📊 监控和管理

### 查看助手状态

```bash
# 查看运行状态
ps aux | grep clawx_integration.py

# 查看日志
tail -f /home/qiu/Git -project/claw-x/claude_code/analysis/*.log
```

### 保存和恢复状态

助手会自动保存进化状态到：
- `suxiao_state.json` - 苏晓的状态
- `yunisi_state.json` - 尤妮丝的状态

状态文件包含：
- 总查询次数
- 工具使用统计
- 命令使用统计
- 进化等级

### 重置进化状态

```bash
# 删除状态文件
rm /home/qiu/Git -project/claw-x/claude_code/analysis/suxiao_state.json
rm /home/qiu/Git -project/claw-x/claude_code/analysis/yunisi_state.json

# 重启助手
python3 clawx_integration.py
```

## 🚀 高级功能

### 1. 自定义命令

编辑 `clawx_integration.py`，在对应助手中添加命令：

```python
def _my_custom_command(self, args, context):
    """自定义命令处理"""
    return {'result': '自定义响应'}

# 注册命令
self.command_system.register_command('my_command', self._my_custom_command)
```

### 2. 添加工具

```python
class MyCustomTool:
    def execute(self, parameters, context=None):
        return "自定义工具响应"

# 注册工具
self.tool_framework.register_tool('my_custom_tool', MyCustomTool)
```

### 3. 调整进化速度

修改 `SessionManager.get_evolution_level()` 方法：

```python
def get_evolution_level(self, session_id):
    session = self.get_session(session_id)
    if not session:
        return 1
    
    points = session.get('evolution_points', 0)
    # 调整阈值
    if points < 5:  # 原来是 10
        return 1
    elif points < 25:  # 原来是 50
        return 2
    # ...
```

## 💡 最佳实践

### 1. 选择合适的助手

- **技术类问题**：使用苏晓（代码、调试、性能）
- **创意类问题**：使用尤妮丝（设计、UX、构思）
- **不确定时**：让系统自动选择

### 2. 提升进化速度

- 多使用不同的工具和命令
- 尝试复杂查询获得更多信息点
- 定期使用 `evolve` 命令

### 3. 保存重要状态

- 定期运行 `report` 查看进化进度
- 退出前自动保存状态
- 备份状态文件防止丢失

## 🎨 个性特点

### 苏晓
- **语气**：专业、冷静、直接
- **风格**：简洁明了
- **专长**：编程、技术分析、系统优化
- **响应格式**：`【技术分析·等级】响应内容`

### 尤妮丝
- **语气**：友好、热情、富有同理心
- **风格**：生动形象、富有感染力
- **专长**：创意设计、用户体验、产品构思
- **响应格式**：`【创意·等级】✨ 响应内容呢～`

## 📞 故障排除

### 问题 1：助手无法启动

```bash
# 检查 Python 版本
python3 --version

# 检查文件权限
chmod +x clawx_integration.py

# 重新运行
python3 clawx_integration.py
```

### 问题 2：状态无法保存

```bash
# 检查目录权限
ls -la /home/qiu/Git -project/claw-x/claude_code/analysis/

# 创建状态文件
touch suxiao_state.json yunisi_state.json
```

### 问题 3：响应缓慢

- 检查系统资源使用情况
- 减少并发查询数量
- 清理过期的状态文件

## 🎯 未来计划

1. **语音交互**：集成语音识别和合成
2. **多模态支持**：支持图片和文件处理
3. **分布式部署**：支持多实例协同工作
4. **插件系统**：支持第三方插件扩展
5. **学习优化**：基于用户反馈的自适应学习

---

**开始使用**：`python3 clawx_integration.py`

**获取帮助**：在程序中输入 `help`

**技术支持**：查看源代码和架构文档