# Week 2 优化计划 - 会话管理增强

## 🎯 目标

将功能等价性从 82% 提升到 88%，重点补齐 Claude Code 的会话管理能力：

1. **完整会话持久化** - 跨会话记忆、恢复、导出
2. **上下文窗口管理** - token 精确计算、动态裁剪
3. **会话状态同步** - 快照、隔离、恢复

---

## 📊 与 Claude Code 的差距

| 能力 | Claude Code | ClawX Week 1 | Week 2 目标 |
|------|-------------|--------------|------------|
| 会话持久化 | ✅ 完整 | ⚠️ 基础 | ✅ 完整 |
| token 精确计算 | ✅ tiktoken | ❌ 估算 | ✅ tiktoken 集成 |
| 动态上下文裁剪 | ✅ 智能 | ❌ 简单截断 | ✅ 优先级算法 |
| 跨会话记忆 | ✅ 支持 | ❌ 不支持 | ✅ 支持 |
| 会话快照 | ✅ JSON 导出 | ❌ 无 | ✅ JSON/文本导出 |
| 会话恢复 | ✅ 自动 | ❌ 无 | ✅ 自动+手动 |

---

## 🚀 Week 2 三大支柱

### 1. PersistentSessionManager（持久化会话管理器）

**当前问题**:
- SessionManager 只在内存中，重启丢失
- 无跨会话记忆提取
- 无会话导出功能

**解决方案**:
```python
class PersistentSessionManager:
    def __init__(self, storage_path='./data/sessions'):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.sessions = {}  # 内存缓存
        self.active_session_id = None
        
    def create_session(self, user_id=None, metadata=None):
        """创建新会话"""
        session_id = f"session_{int(time.time())}_{uuid4().hex[:8]}"
        session = {
            'id': session_id,
            'user_id': user_id,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'metadata': metadata or {},
            'messages': [],  # 消息历史
            'context': {},   # 工作上下文
            'memory_snapshot': {},  # 记忆快照
            'tools_used': [],  # 工具使用记录
            'evolution_snapshot': None  # 进化状态
        }
        self.sessions[session_id] = session
        self.active_session_id = session_id
        self._save_to_disk(session_id)
        return session_id
    
    def save_session(self, session_id=None):
        """保存会话到磁盘"""
        session_id = session_id or self.active_session_id
        if session_id and session_id in self.sessions:
            self._save_to_disk(session_id)
    
    def load_session(self, session_id):
        """从磁盘加载会话"""
        session_file = self.storage_path / f"{session_id}.json"
        if session_file.exists():
            with open(session_file, 'r', encoding='utf-8') as f:
                session = json.load(f)
                self.sessions[session_id] = session
                return session
        return None
    
    def list_sessions(self, user_id=None):
        """列出所有会话"""
        sessions = []
        for file in self.storage_path.glob("*.json"):
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    session = json.load(f)
                    if user_id is None or session.get('user_id') == user_id:
                        sessions.append({
                            'id': session['id'],
                            'created_at': session['created_at'],
                            'message_count': len(session['messages']),
                            'user_id': session.get('user_id')
                        })
            except:
                continue
        return sorted(sessions, key=lambda x: x['created_at'], reverse=True)
    
    def export_session(self, session_id, format='json'):
        """导出会话"""
        session = self.sessions.get(session_id) or self.load_session(session_id)
        if not session:
            return None
        
        if format == 'json':
            return json.dumps(session, ensure_ascii=False, indent=2)
        elif format == 'text':
            return self._format_as_text(session)
        else:
            return session
    
    def restore_session(self, session_id):
        """恢复会话为活动会话"""
        session = self.load_session(session_id)
        if session:
            self.active_session_id = session_id
            self.sessions[session_id] = session
            return session
        return None
    
    def _save_to_disk(self, session_id):
        """保存到磁盘"""
        session = self.sessions.get(session_id)
        if session:
            session['updated_at'] = datetime.now().isoformat()
            file_path = self.storage_path / f"{session_id}.json"
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(session, f, ensure_ascii=False, indent=2)
    
    def _format_as_text(self, session):
        """格式化为可读文本"""
        lines = [
            f"会话 ID: {session['id']}",
            f"创建时间: {session['created_at']}",
            f"消息数: {len(session['messages'])}",
            "",
            "=== 消息历史 ==="
        ]
        for msg in session['messages']:
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')[:100]  # 截断
            lines.append(f"\n[{role}] {content}...")
        return "\n".join(lines)
```

---

### 2. TokenAwareContextManager（Token 感知上下文管理器）

**当前问题**:
- 简单计数，无精确 token 计算
- 固定截断，无智能优先级
- 未集成到主流程

**解决方案**:
```python
try:
    import tiktoken
    HAS_TIKTOKEN = True
except ImportError:
    HAS_TIKTOKEN = False

class TokenAwareContextManager:
    """Token 感知的上下文管理器"""
    
    def __init__(self, model_context_size=128000, strategy='smart_crop'):
        self.model_context_size = model_context_size
        self.strategy = strategy  # 'smart_crop', 'aggressive', 'preserve_recent'
        self.encoder = None
        
        if HAS_TIKTOKEN:
            try:
                # 尝试 cl100k_base（Claude/OpenAI 通用）
                self.encoder = tiktoken.get_encoding("cl100k_base")
            except:
                try:
                    # 回退到 utf-8 编码
                    self.encoder = tiktoken.encoding_for_model("gpt-4")
                except:
                    self.encoder = None
        
        self.stats = {
            'total_tokens_processed': 0,
            'total_tokens_trimmed': 0,
            'trim_operations': 0
        }
    
    def count_tokens(self, text: str) -> int:
        """精确计算 token 数"""
        if self.encoder:
            return len(self.encoder.encode(text))
        # 粗略估算：英文 4 字符/token，中文 1.5 字符/token
        # 简化：每 4 个字符约 1 token
        return len(text) // 4 + 1
    
    def count_message_tokens(self, messages: List[Dict]) -> int:
        """计算消息列表的总 token 数"""
        total = 0
        for msg in messages:
            if isinstance(msg, dict):
                content = msg.get('content', '')
                total += self.count_tokens(content)
                # 加上消息结构的 overhead（约 4-5 tokens）
                total += 4
        return total
    
    def ensure_context_fit(self, messages: List[Dict], 
                          system_prompt: str = None,
                          reserved_tokens: int = 1000) -> List[Dict]:
        """
        确保上下文不超过限制
        
        策略:
        1. 计算当前 token 数
        2. 如果超限，按优先级裁剪
        3. 保留 system prompt、最近消息、高重要性消息
        """
        total_tokens = self.count_tokens(system_prompt or "") + reserved_tokens
        selected_messages = []
        
        # 首先添加 system message（如果有）
        if system_prompt:
            selected_messages.append({'role': 'system', 'content': system_prompt})
        
        # 从新到旧遍历，保留最重要的
        messages_reversed = list(reversed(messages))
        
        for msg in messages_reversed:
            msg_tokens = self.count_tokens(msg.get('content', '')) + 4
            
            if total_tokens + msg_tokens > self.model_context_size * 0.95:
                # 空间不足，跳过此消息
                self.stats['total_tokens_trimmed'] += msg_tokens
                self.stats['trim_operations'] += 1
                continue
            
            selected_messages.insert(0, msg)  # 插入到开头（保持原顺序）
            total_tokens += msg_tokens
        
        self.stats['total_tokens_processed'] += total_tokens
        
        return selected_messages
    
    def get_stats(self):
        """获取统计信息"""
        return self.stats.copy()
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {k: 0 for k in self.stats}
```

---

### 3. SessionAwareQueryEngine（会话感知查询引擎）

**集成方案**:
- 将 PersistentSessionManager 集成到主循环
- 每个用户有独立会话，自动加载最新
- 支持 `/sessions` 命令管理会话

**新命令**:
```bash
/sessions                    # 列出所有会话
/sessions export <id>        # 导出会话
/sessions restore <id>       # 恢复会话
/sessions delete <id>       # 删除会话
```

---

## 📋 实现清单

### Day 1: PersistentSessionManager
- [ ] 创建 `persistent_session.py`
- [ ] 实现会话 CRUD
- [ ] 实现 JSON 序列化
- [ ] 测试保存/加载/导出

### Day 2: TokenAwareContextManager
- [ ] 创建 `token_aware_context.py`
- [ ] 集成 tiktoken（可选依赖）
- [ ] 实现智能裁剪算法
- [ ] 测试 token 计算准确性

### Day 3: 集成到主系统
- [ ] 修改 `IntelligentQueryEngine` 使用会话管理器
- [ ] 修改 `process_query` 保存消息到会话
- [ ] 添加会话恢复（启动时自动加载最新会话）
- [ ] 测试完整流程

### Day 4: 新命令和用户界面
- [ ] 添加 `/sessions` 系列命令
- [ ] 添加会话选择器（可选）
- [ ] 优化错误处理
- [ ] 用户文档更新

### Day 5: 测试和优化
- [ ] 端到端测试（创建→使用→保存→恢复）
- [ ] 性能测试（大量消息场景）
- [ ] token 计算对比验证
- [ ] 文档完善

---

## 🔧 技术细节

### 1. 会话数据结构
```json
{
  "id": "session_12345678_abcdef12",
  "user_id": "user_123",
  "created_at": "2026-04-04T08:30:00+08:00",
  "updated_at": "2026-04-04T09:15:00+08:00",
  "metadata": {"agent": "SuXiao", "version": "1.0"},
  "messages": [
    {
      "role": "user",
      "content": "帮我分析这段代码...",
      "timestamp": "2026-04-04T08:30:05+08:00",
      "tools_used": ["code_analyzer"],
      "intent": "technical"
    },
    {
      "role": "assistant",
      "content": "我分析了你的代码...",
      "timestamp": "2026-04-04T08:30:15+08:00",
      "evolution_gained": 5,
      "response_time": 0.45
    }
  ],
  "context": {
    "current_task": "代码分析",
    "working_directory": "/home/user/project",
    "environment": {"python_version": "3.12"}
  },
  "memory_snapshot": {
    "short_term": [...],
    "working": {...}
  },
  "tools_used": [
    {"tool": "code_analyzer", "count": 3, "total_time": 2.3}
  ],
  "evolution_snapshot": {
    "level": 3,
    "exp": 150,
    "achievements": [...]
  }
}
```

### 2. 消息格式标准化
```python
class Message:
    """标准化的消息格式"""
    def __init__(self, role, content, **kwargs):
        self.role = role  # 'user' | 'assistant' | 'system' | 'tool'
        self.content = content
        self.timestamp = kwargs.get('timestamp', datetime.now().isoformat())
        self.metadata = kwargs.get('metadata', {})
    
    def to_dict(self):
        return {
            'role': self.role,
            'content': self.content,
            'timestamp': self.timestamp,
            **self.metadata
        }
```

### 3. 会话生命周期

```
┌─────────────┐
│ 用户启动    │
│ 系统        │
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ 检查是否有最新会话  │◄─┐
│ → 有: 询问是否恢复 │   │
│ → 无: 创建新会话   │   │
└──────┬──────────────┘   │
       │                   │
       ▼                   │
┌─────────────────────┐   │
│ 用户对话            │   │
│ → 消息存入会话      │   │
│ → 定期自动保存      │   │
└──────┬──────────────┘   │
       │                   │
       ▼                   │
┌─────────────────────┐   │
│ 用户退出/系统关闭   │   │
│ → 自动保存会话      │   │
└─────────────────────┘   │
                           │
┌─────────────────────┐   │
│ 用户再次启动        │   │
│ → 列出可用会话      │   │
│ → 选择/创建新会话   │   │
└─────────────────────┘───┘
```

---

## 🎯 成功标准

Week 2 完成时，应达到：

✅ **功能标准**:
- 会话自动保存（每 N 条消息或每 M 分钟）
- 会话恢复（启动时自动或手动选择）
- 会话导出（JSON 和文本格式）
- Token 精确计算（误差 < 5%）
- 智能裁剪（保留 system + 最近 10 条 + 高重要性）
- 上下文始终 < 90% 限制

✅ **测试标准**:
- 会话持久化测试（保存/加载一致性）
- token 计算准确性测试（对比 tiktoken 官方）
- 上下文裁剪测试（超长对话无错误）
- 性能测试（1000+ 消息无卡顿）

✅ **集成标准**:
- 与现有 P1-P3 功能兼容
- 不引入性能回归（启动时间 < 1.2s）
- 不增加内存泄漏
- 向后兼容 Week 1

---

## 📈 预期成果

### 功能增长
- 命令数: 18 → **24**（+6 个会话管理命令）
- 功能等价性: 82% → **88%**（+6pp）

### 用户体验
- ✅ 对话不丢失（即使重启）
- ✅ 跨设备同步（如果共享数据目录）
- ✅ 历史回顾（导出会话）
- ✅ Token 控制（智能裁剪）

### 技术债务
- ✅ 上下文管理标准化
- ✅ 会话数据可移植性
- ✅ 为 Week 3 打下基础

---

## 🚀 立即开始

让我创建 Week 2 的核心代码文件：

1. `persistent_session.py` - 会话管理器
2. `token_aware_context.py` - Token 上下文管理
3. `week2_integrate.py` - 集成脚本
4. `test_week2_sessions.py` - 测试套件

**预计总代码量**: ~800 行

---

**是否立即开始实现 Week 2？**

我可以分 3 步进行：

1. **今天**：实现 PersistentSessionManager（核心）
2. **明天**：实现 TokenAwareContextManager
3. **后天**：集成和测试

或者更紧凑：**1天内完成所有**（~4小时编码 + 1小时测试）

你想要哪种节奏？或者有什么修改建议？

