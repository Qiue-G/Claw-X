# Orchestrator Pipeline 演示

运行 5 个 AI 助手（苏晓 + Explore/Plan/Verify）协作处理复杂任务的完整示例。

## 文件

- `demo_orchestrator_pipeline.py` - 演示脚本

## 运行

```bash
cd /home/qiu/Git -project/claw-x/.openclaw/skills/clawx_assistant
python3 demo_orchestrator_pipeline.py
```

## 预期输出

- 补丁加载（Week 5-10）
- 苏晓路由：检测到“从头实现” → 触发 `plan+explore+verify` pipeline
- 后台 Agent 执行日志：
  - PlanAgent 任务分解
  - ExploreAgent 信息收集（关键词搜索）
  - VerifyAgent 结果校验
- 最终回复：Pipeline 格式化报告（📋 阶段、结果）

## 说明

- 脚本会实例化 `EnhancedSuXiao`，自动加载所有补丁
- 无需额外参数或配置
- 如需测试尤妮丝，可将类名改为 `EnhancedYunisi` 并输出尤妮丝专属特征
