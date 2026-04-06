"""
工具编排器 - 智能批次执行

核心功能:
1. 自动将工具调用分为并发/串行批次
2. 只读工具组可并行执行
3. 写操作严格串行（避免竞态）
4. 保留原始顺序（相邻只读合并）

参考: Claude Code 的 tool orchestration 设计
"""

import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import time


# ==================== 数据模型 ====================

class ToolCategory(Enum):
    """工具分类"""
    READ_ONLY = 'read_only'      # 只读操作（可并发）
    WRITE = 'write'              # 写操作（必须串行）
    MIXED = 'mixed'              # 混合操作（保守串行）


@dataclass
class ToolCall:
    """工具调用定义"""
    tool_name: str
    args: Dict[str, Any]
    context: Optional[Any] = None
    is_read_only: bool = False  # 是否为只读操作
    timeout: float = 30.0
    
    def __post_init__(self):
        """自动推断只读/写属性"""
        if not self.is_read_only:
            self.is_read_only = self._infer_read_only()
    
    def _infer_read_only(self) -> bool:
        """根据工具名推断只读/写"""
        READ_ONLY_TOOLS = {
            'system_status', 'cost', 'search', 'find', 'read_files',
            'glob', 'grep',
            'git_status', 'git_diff', 'git_log',
            'ps', 'top', 'env', 'whoami', 'ping',
            'bash'  # 假设 bash 只读（实际需根据内容判断）
        }
        
        # 精确匹配
        if self.tool_name in READ_ONLY_TOOLS:
            return True
        
        # 模式匹配
        if self.tool_name.startswith(('search', 'find', 'read', 'glob', 'grep')):
            return True
        if self.tool_name.startswith('git_') and any(op in self.tool_name for op in ['status', 'diff', 'log', 'show']):
            return True
        
        return False


@dataclass
class ToolBatch:
    """工具批次"""
    tools: List[ToolCall]
    is_concurrent: bool = True  # True=并发执行，False=串行
    batch_id: int = field(default_factory=lambda: int(time.time() * 1000))


@dataclass
class ToolResult:
    """工具执行结果"""
    tool_name: str
    success: bool
    result: Any
    execution_time: float = 0.0
    error: Optional[str] = None


# ==================== 工具编排器 ====================

class ToolOrchestrator:
    """
    工具编排器
    
    使用示例:
        orchestrator = ToolOrchestrator()
        
        tool_calls = [
            ToolCall('glob', {'pattern': '**/*.py'}, is_read_only=True),
            ToolCall('file_read', {'path': 'main.py'}, is_read_only=True),
            ToolCall('file_edit', {...}, is_read_only=False),
            ToolCall('git_commit', {...}, is_read_only=False),
        ]
        
        results = await orchestrator.execute(tool_calls)
    """
    
    def __init__(
        self,
        max_concurrent: int = 5,
        enable_batching: bool = True
    ):
        """
        初始化编排器
        
        Args:
            max_concurrent: 最大并发数（默认 5）
            enable_batching: 启用批次分区
        """
        self.max_concurrent = max_concurrent
        self.enable_batching = enable_batching
        
        # 只读工具白名单（可从配置加载）
        self.read_only_tools = {
            'system_status', 'cost', 'search', 'find', 'read_files',
            'glob', 'grep', 'file_read',
            'git_status', 'git_diff', 'git_log', 'git_show',
            'ps', 'top', 'env', 'whoami', 'ping',
            'bash'  # 假设 bash 默认为只读（实际由安全检查决定）
        }
    
    def partition_into_batches(self, tool_calls: List[ToolCall]) -> List[ToolBatch]:
        """
        将工具调用分区为批次
        
        策略: 保持原始顺序，只读块内并发，写块串行
        转换边界自动拆分批次。
        
        示例:
            输入: [T1(read), T2(read), T3(write), T4(read), T5(write)]
            输出: [
                Batch1(concurrent=True, tools=[T1,T2]),
                Batch2(concurrent=False, tools=[T3]),
                Batch3(concurrent=True, tools=[T4]),
                Batch4(concurrent=False, tools=[T5])
            ]
        """
        if not self.enable_batching:
            # 不启用批次时，所有工具串行执行
            return [ToolBatch(tools=tool_calls, is_concurrent=False)]
        
        batches = []
        current_batch = ToolBatch(tools=[], is_concurrent=True)
        
        for call in tool_calls:
            is_read = call.is_read_only
            
            # 如果当前批次类型匹配，添加进去
            if (current_batch.is_concurrent and is_read) or (not current_batch.is_concurrent and not is_read):
                current_batch.tools.append(call)
            else:
                # 类型切换，提交当前批次，开始新批次
                if current_batch.tools:
                    batches.append(current_batch)
                current_batch = ToolBatch(tools=[call], is_concurrent=is_read)
        
        # 提交最后一个批次
        if current_batch.tools:
            batches.append(current_batch)
        
        return batches
    
    async def execute_tool_call(self, tool_call: ToolCall) -> ToolResult:
        """执行单个工具调用"""
        start_time = time.time()
        
        try:
            # 获取处理器（通过 context）
            handler = self._get_handler(tool_call.tool_name)
            
            # 执行
            result = await handler(tool_call.args, tool_call.context)
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                tool_name=tool_call.tool_name,
                success=result.get('success', True) and 'error' not in result,
                result=result,
                execution_time=execution_time,
                error=result.get('error')
            )
            
        except Exception as e:
            return ToolResult(
                tool_name=tool_call.tool_name,
                success=False,
                result=None,
                execution_time=time.time() - start_time,
                error=str(e)
            )
    
    def _get_handler(self, tool_name: str):
        """获取工具处理器（需由外部注入）"""
        # 这里需要访问 Agent 的 command_system
        # 执行时才获取，以支持动态命令
        raise NotImplementedError("子类需实现 _get_handler")
    
    async def execute(self, tool_calls: List[ToolCall]) -> List[ToolResult]:
        """
        执行工具调用列表（主入口）
        
        返回所有工具的结果列表，顺序与输入相同。
        """
        if not tool_calls:
            return []
        
        # 1. 分区
        batches = self.partition_into_batches(tool_calls)
        
        # 调试信息
        batch_info = [
            f"Batch{i+1}: {len(batch.tools)} tools, concurrent={batch.is_concurrent}"
            for i, batch in enumerate(batches)
        ]
        print(f"🔍 工具编排: {len(tool_calls)} 个工具 → {len(batches)} 个批次")
        for info in batch_info:
            print(f"   {info}")
        
        # 2. 执行所有批次
        all_results = []
        
        for batch in batches:
            if batch.is_concurrent and len(batch.tools) > 1:
                # 并发执行
                print(f"  ⚡ 批次 {batch.batch_id}: 并发执行 {len(batch.tools)} 个只读工具")
                batch_results = await self._execute_concurrent(batch.tools)
            else:
                # 串行执行
                print(f"  🐢 批次 {batch.batch_id}: 串行执行 {len(batch.tools)} 个工具")
                batch_results = await self._execute_serial(batch.tools)
            
            all_results.extend(batch_results)
        
        return all_results
    
    async def _execute_concurrent(self, tool_calls: List[ToolCall]) -> List[ToolResult]:
        """并发执行多个工具"""
        tasks = [self.execute_tool_call(call) for call in tool_calls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常
        processed = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed.append(ToolResult(
                    tool_name=tool_calls[i].tool_name,
                    success=False,
                    result=None,
                    error=str(result)
                ))
            else:
                processed.append(result)
        
        return processed
    
    async def _execute_serial(self, tool_calls: List[ToolCall]) -> List[ToolResult]:
        """串行执行多个工具"""
        results = []
        for call in tool_calls:
            result = await self.execute_tool_call(call)
            results.append(result)
            
            # 如果失败且是写操作，中止后续执行？
            # 暂不实现，继续执行
            
        return results
    
    def get_statistics(self, results: List[ToolResult]) -> Dict[str, Any]:
        """生成执行统计"""
        total = len(results)
        success = sum(1 for r in results if r.success)
        failed = total - success
        
        total_time = sum(r.execution_time for r in results)
        avg_time = total_time / total if total > 0 else 0
        
        concurrent_count = sum(1 for r in results if r.execution_time > 0)
        
        return {
            'total_tools': total,
            'success': success,
            'failed': failed,
            'total_time': round(total_time, 3),
            'average_time': round(avg_time, 3),
            'concurrent_count': concurrent_count,
            'success_rate': f"{(success/total*100):.1f}%" if total > 0 else '0%'
        }


# ==================== 适配器：集成到 Agent ====================

class AgentToolOrchestrator(ToolOrchestrator):
    """
    适配 Agent 的编排器
    
    重写 _get_handler 方法，从 Agent.command_system 获取处理器
    """
    
    def __init__(self, agent, max_concurrent: int = 5):
        super().__init__(max_concurrent=max_concurrent)
        self.agent = agent
    
    def _get_handler(self, tool_name: str):
        """从 Agent 的命令系统获取处理器"""
        if tool_name in self.agent.command_system.commands:
            cmd_info = self.agent.command_system.commands[tool_name]
            if 'handler' in cmd_info:
                return cmd_info['handler']
            else:
                # 兼容：直接调用 process_command
                return lambda args, ctx: self.agent.command_system.execute_command(tool_name, args, ctx)
        else:
            raise ValueError(f"未知命令: {tool_name}")


# ==================== 测试 ====================

async def test_orchestrator():
    """测试工具编排器"""
    print("🧪 测试工具编排器")
    
    # 创建普通编排器（不需要 Agent）
    orchestrator = ToolOrchestrator(max_concurrent=5)
    
    # 模拟处理器字典
    handlers = {
        'search': lambda args, ctx: asyncio.sleep(args.get('delay', 0.1)) or {'result': 'search 完成'},
        'grep': lambda args, ctx: asyncio.sleep(args.get('delay', 0.15)) or {'result': 'grep 完成'},
        'find': lambda args, ctx: asyncio.sleep(args.get('delay', 0.1)) or {'result': 'find 完成'},
        'git_commit': lambda args, ctx: asyncio.sleep(args.get('delay', 0.05)) or {'result': 'commit 完成'},
        'bash': lambda args, ctx: asyncio.sleep(args.get('delay', 0.05)) or {'result': 'bash 完成'},
    }
    
    # 修补 execute_tool_call 使用 handlers
    original_execute = orchestrator.execute_tool_call
    async def patched_execute(tool_call):
        start = time.time()
        try:
            if tool_call.tool_name in handlers:
                result = await handlers[tool_call.tool_name](tool_call.args, tool_call.context)
                return ToolResult(
                    tool_name=tool_call.tool_name,
                    success=True,
                    result=result,
                    execution_time=time.time() - start
                )
            else:
                return ToolResult(
                    tool_name=tool_call.tool_name,
                    success=False,
                    result=None,
                    error=f'未知工具: {tool_call.tool_name}'
                )
        except Exception as e:
            return ToolResult(
                tool_name=tool_call.tool_name,
                success=False,
                result=None,
                execution_time=time.time() - start,
                error=str(e)
            )
    
    orchestrator.execute_tool_call = patched_execute
    
    # 构造测试调用
    tool_calls = [
        ToolCall('search', {'delay': 0.2}, is_read_only=True),
        ToolCall('grep', {'delay': 0.15}, is_read_only=True),
        ToolCall('find', {'delay': 0.1}, is_read_only=True),
        ToolCall('git_commit', {'delay': 0.05}, is_read_only=False),
        ToolCall('bash', {'delay': 0.05}, is_read_only=False),
    ]
    
    # 执行
    start = time.time()
    results = await orchestrator.execute(tool_calls)
    elapsed = time.time() - start
    
    # 统计
    stats = orchestrator.get_statistics(results)
    
    print(f"\n📊 执行结果:")
    print(f"   总工具数: {stats['total_tools']}")
    print(f"   成功: {stats['success']}, 失败: {stats['failed']}")
    print(f"   总耗时: {stats['total_time']}s")
    print(f"   平均耗时: {stats['average_time']}s")
    print(f"   成功率: {stats['success_rate']}")
    
    # 性能提升计算
    total_delay = sum(tc.args.get('delay', 0.1) for tc in tool_calls)
    improvement = ((total_delay - elapsed) / total_delay) * 100 if total_delay > 0 else 0
    
    print(f"\n⚡ 性能提升: {improvement:.1f}% (预估全串行: {total_delay:.2f}s, 实际: {elapsed:.2f}s)")
    
    return stats['success_rate'] == '100.0%'


if __name__ == '__main__':
    import asyncio
    success = asyncio.run(test_orchestrator())
    print(f"\n{'✅ 编排器测试通过' if success else '❌ 测试失败'}")
    exit(0 if success else 1)