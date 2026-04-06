# P3 高级功能实施计划

## 📅 规划时间
2026-04-03 ~ 2026-04-10 (1周)

## 🎯 P3 核心目标

### 1. MCP (Model Context Protocol) 完整实现
**优先级**: 🔴 最高
**预期收益**: 支持外部工具集成、标准化API

**实施内容**:
- ✅ MCP 客户端实现
- ✅ 工具发现和注册
- ✅ 上下文传输协议
- ✅ 错误处理和重连

**里程碑**:
- Day 1: MCP 协议基础框架
- Day 2: 工具发现和调用
- Day 3: 上下文序列化
- Day 4: 集成测试

---

### 2. 流式响应 (Streaming Response)
**优先级**: 🔴 最高
**预期收益**: 用户体验提升，实时反馈

**实施内容**:
- ✅ Generator 模式支持
- ✅ 分块传输编码
- ✅ 前端实时渲染
- ✅ 中断和恢复

**里程碑**:
- Day 1: 流式输出基础
- Day 2: 分块传输实现
- Day 3: 前端集成（演示）
- Day 4: 测试和优化

---

### 3. 高级计划模式 (Advanced Planning)
**优先级**: 🟡 中高
**预期收益**: 复杂任务分解更智能

**实施内容**:
- ✅ LLM驱动的任务分解
- ✅ 依赖图自动生成
- ✅ 动态步骤调整
- ✅ 进度可视化

**里程碑**:
- Day 1: LLM集成接口
- Day 2: 分解算法实现
- Day 3: 依赖分析
- Day 4: 可视化输出

---

### 4. 性能监控面板 (Monitoring Dashboard)
**优先级**: 🟡 中
**预期收益**: 系统可观测性

**实施内容**:
- ✅ 指标收集（响应时间、错误率、工具使用）
- ✅ 实时图表（使用ASCII或简单Web）
- ✅ 告警机制
- ✅ 日志聚合

**里程碑**:
- Day 1: 指标收集器
- Day 2: 图表生成
- Day 3: 告警规则
- Day 4: 集成展示

---

## 📋 详细实施方案

### 1. MCP 实现

#### 1.1 MCP 客户端基础
```python
class MCPClient:
    """MCP 协议客户端"""
    def __init__(self, server_url):
        self.server_url = server_url
        self.session = requests.Session()
        self.tools = {}
    
    def connect(self):
        """连接到 MCP 服务器"""
        # 握手协议
        pass
    
    def list_tools(self):
        """获取可用工具列表"""
        pass
    
    def call_tool(self, tool_name, arguments):
        """调用远程工具"""
        pass
```

#### 1.2 工具注册
```python
class MCPIntegration:
    """MCP 集成管理"""
    def __init__(self, query_engine):
        self.query_engine = query_engine
        self.clients = {}
    
    def register_mcp_server(self, name, url):
        """注册 MCP 服务器"""
        client = MCPClient(url)
        client.connect()
        tools = client.list_tools()
        self.clients[name] = client
        return tools
```

#### 1.3 集成到工具框架
```python
# 在 IntelligentQueryEngine 中添加 MCP 工具执行
if tool_name.startswith('mcp:'):
    server, tool = tool_name.split(':', 1)
    result = self.mcp_integration.call_tool(server, tool, parameters)
```

---

### 2. 流式响应

#### 2.1 流式输出基础
```python
class StreamableResponse:
    """可流式响应的基类"""
    def __init__(self, query_engine):
        self.query_engine = query_engine
    
    def stream_process(self, query, callback):
        """流式处理查询"""
        # 1. 意图识别（立即返回）
        intent = self.query_engine.intent_classifier.analyze(query)
        callback('intent', {'intent': intent})
        
        # 2. 工具执行（流式）
        if intent['tools']:
            for tool_name in intent['tools']:
                # 开始执行工具
                callback('tool_start', {'tool': tool_name})
                
                # 分块接收结果
                for chunk in self._execute_tool_streaming(tool_name):
                    callback('tool_chunk', {'chunk': chunk})
                
                callback('tool_end', {'tool': tool_name})
        
        # 3. 结果合成（流式）
        for part in self._synthesize_streaming():
            callback('synthesis', {'part': part})
```

#### 2.2 分块传输
```python
def _execute_tool_streaming(self, tool_name, parameters):
    """工具流式执行"""
    tool = self.tool_framework.get_tool(tool_name)
    if hasattr(tool, 'stream_execute'):
        # 工具本身支持流式
        for chunk in tool.stream_execute(parameters):
            yield chunk
    else:
        # 传统工具，包装为单块
        result = tool.execute(parameters)
        yield result
```

#### 2.3 前端集成（演示）
```python
# 简单 CLI 流式显示
def display_stream(callback):
    print("🔄 开始处理...", end='', flush=True)
    for event_type, data in callback:
        if event_type == 'intent':
            print(f"\n🎯 意图: {data['intent']}")
        elif event_type == 'tool_start':
            print(f"\n🔧 执行工具: {data['tool']}")
        elif event_type == 'tool_chunk':
            print(data['chunk'], end='', flush=True)
        elif event_type == 'synthesis':
            print(data['part'], end='', flush=True)
    print("\n✅ 完成")
```

---

### 3. 高级计划模式

#### 3.1 LLM驱动的任务分解
```python
class LLMPlanner:
    """基于LLM的智能计划器"""
    def __init__(self, query_engine):
        self.query_engine = query_engine
    
    def decompose_task(self, task_description):
        """使用LLM分解任务"""
        prompt = f"""
        请将以下任务分解为可执行的步骤：
        
        任务：{task_description}
        
        要求：
        1. 每个步骤有明确的名称和描述
        2. 标注步骤类型（分析/设计/实现/测试等）
        3. 估计所需时间（分钟）
        4. 识别步骤之间的依赖关系
        
        输出格式：JSON
        {{
          "steps": [
            {{
              "id": 1,
              "name": "步骤名称",
              "description": "详细描述",
              "type": "analysis|design|implementation|testing|optimization",
              "estimated_time": 10,
              "dependencies": []
            }}
          ]
        }}
        """
        
        # 调用 LLM（这里可以使用 Ollama 或 OpenAI API）
        response = self.query_engine._call_llm(prompt)
        return json.loads(response)
```

#### 3.2 依赖图生成
```python
def build_dependency_graph(self, steps):
    """构建依赖图"""
    graph = nx.DiGraph()
    for step in steps:
        graph.add_node(step['id'], **step)
        for dep in step.get('dependencies', []):
            graph.add_edge(dep, step['id'])
    return graph

def topological_sort(self, graph):
    """拓扑排序执行顺序"""
    return list(nx.topological_sort(graph))
```

#### 3.3 动态调整
```python
def adjust_plan_dynamically(self, plan, completed_steps, results):
    """根据执行结果动态调整计划"""
    # 分析已完成步骤的结果
    for step_id, result in results.items():
        if 'error' in result:
            # 发现新问题，可能需要添加额外步骤
            new_steps = self._generate_fix_steps(result['error'])
            plan['steps'].extend(new_steps)
    
    # 重新计算依赖
    plan['dependencies'] = self._analyze_dependencies(plan['steps'])
    return plan
```

---

### 4. 性能监控面板

#### 4.1 指标收集
```python
class MetricsCollector:
    """系统指标收集器"""
    def __init__(self):
        self.metrics = {
            'response_times': [],
            'tool_calls': 0,
            'errors': 0,
            'sessions': 0
        }
    
    def record_response_time(self, time_ms):
        self.metrics['response_times'].append(time_ms)
    
    def record_tool_call(self):
        self.metrics['tool_calls'] += 1
    
    def record_error(self):
        self.metrics['errors'] += 1
    
    def get_summary(self):
        return {
            'avg_response_time': sum(self.metrics['response_times']) / len(self.metrics['response_times']) if self.metrics['response_times'] else 0,
            'total_tool_calls': self.metrics['tool_calls'],
            'error_rate': self.metrics['errors'] / max(self.metrics['tool_calls'], 1),
            'p95_response_time': np.percentile(self.metrics['response_times'], 95) if len(self.metrics['response_times']) > 0 else 0
        }
```

#### 4.2 ASCII 仪表板
```python
class Dashboard:
    """ASCII 仪表板"""
    def __init__(self, collector):
        self.collector = collector
    
    def render(self):
        summary = self.collector.get_summary()
        
        print("\n" + "="*50)
        print("📊 系统监控面板")
        print("="*50)
        print(f"平均响应时间: {summary['avg_response_time']:.2f}ms")
        print(f"P95响应时间:  {summary['p95_response_time']:.2f}ms")
        print(f"工具调用次数: {summary['total_tool_calls']}")
        print(f"错误率:       {summary['error_rate']:.2%}")
        print("="*50)
```

#### 4.3 集成到主循环
```python
# 在 main() 循环中，可以按 'd' 显示仪表板
if user_input.lower() == 'dashboard':
    dashboard = Dashboard(metrics_collector)
    dashboard.render()
    continue
```

---

## 🔄 实施顺序（建议）

### Day 1-2: MCP 基础
1. 设计 MCP 协议客户端架构
2. 实现连接和握手
3. 工具发现和调用
4. 测试连接外部 MCP 服务器

### Day 3-4: 流式响应
1. 重构 `IntelligentQueryEngine.process_query` 支持 generator
2. 实现流式工具执行
3. CLI 流式显示
4. 测试中断和恢复

### Day 5-6: 高级计划
1. 集成 LLM API（可以是本地 Ollama）
2. 实现智能分解算法
3. 依赖图生成和执行
4. 测试复杂任务

### Day 7: 监控面板
1. 指标收集器
2. ASCII 仪表板
3. 集成测试
4. 文档编写

---

## 📦 依赖要求

### MCP 实现
- `requests` 或 `aiohttp` (HTTP 客户端)
- `websockets` (可选，如果支持 WebSocket)

### 流式响应
- 无需额外依赖，Python generator 即可

### 高级计划
- `openai` 或 `ollama` Python 库 (LLM 调用)
- `networkx` (依赖图)

### 监控面板
- `numpy` (百分位数计算，可选)
- 标准库 `statistics` 也可用

---

## 🎯 成功标准

- ✅ MCP 能成功连接至少一个外部服务器并调用工具
- ✅ 流式响应能实时显示处理过程，无阻塞
- ✅ 计划模式能使用 LLM 分解复杂任务，准确率 >80%
- ✅ 监控面板能实时显示关键指标，更新频率 1秒

---

## 📚 参考资源

- **MCP 协议**: https://github.com/context-labs/mcp
- **流式响应**: Python Generator, FastAPI StreamingResponse
- **任务规划**: LLM-as-a-Judge, Chain-of-Thought
- **监控**: Prometheus Client, Grafana

---

## 💡 快速开始

### 安装依赖
```bash
cd "/home/qiu/Git -project/claw-x/claude_code/analysis"
pip install requests ollama networkx
```

### 运行测试
```bash
# MCP 测试
python3 test_mcp_integration.py

# 流式测试
python3 test_streaming_response.py

# 计划模式测试
python3 test_advanced_planning.py

# 监控测试
python3 test_monitoring_dashboard.py
```

---

**P3 计划已就绪！开始实施吧！** 🚀
