# -*- coding: utf-8 -*-
"""
Week 2 核心模块 2: TokenAwareContextManager
Token 感知的上下文窗口管理器 - 精确计算、智能裁剪
"""

import re
from typing import List, Dict, Any


try:
    import tiktoken
    HAS_TIKTOKEN = True
except ImportError:
    HAS_TIKTOKEN = False
    print("⚠️  tiktoken 未安装，将使用粗略估算（pip install tiktoken 安装）")


class TokenAwareContextManager:
    """Token 感知上下文管理器"""
    
    def __init__(self, model_context_size: int = 128000, strategy: str = 'smart_crop'):
        """
        初始化
        
        Args:
            model_context_size: 模型最大上下文（tokens）
            strategy: 裁剪策略 ('smart_crop', 'aggressive', 'preserve_recent', 'preserve_important')
        """
        self.model_context_size = model_context_size
        self.strategy = strategy
        self.encoder = None
        
        if HAS_TIKTOKEN:
            try:
                # 尝试 cl100k_base（Claude/OpenAI 通用）
                self.encoder = tiktoken.get_encoding("cl100k_base")
            except:
                try:
                    # 回退到 gpt-4 编码
                    self.encoder = tiktoken.encoding_for_model("gpt-4")
                except:
                    self.encoder = None
        
        # 统计信息
        self.stats = {
            'total_tokens_processed': 0,
            'total_tokens_trimmed': 0,
            'trim_operations': 0,
            'crop_decisions': []  # 记录裁剪决策
        }
    
    def count_tokens(self, text: str) -> int:
        """精确计算文本 token 数"""
        if not text:
            return 0
        
        if self.encoder:
            try:
                return len(self.encoder.encode(text))
            except:
                pass
        
        # 粗略估算（适用于无 tiktoken 环境）
        # 英文约 4 字符/token，中文约 1.5 字符/token
        # 这里使用保守估计：平均 3 字符/token
        return len(text) // 3 + 1
    
    def count_message_tokens(self, message: Dict) -> int:
        """计算单条消息的 token 数"""
        # 消息格式: {'role': 'user', 'content': '...', ...}
        content = message.get('content', '')
        base_tokens = self.count_tokens(content)
        
        # API 开销：每条消息约 4-5 tokens
        overhead = 4
        
        # 如果有工具调用信息，额外增加
        if 'tool_calls' in message:
            overhead += 10
        
        return base_tokens + overhead
    
    def count_messages_tokens(self, messages: List[Dict]) -> int:
        """计算消息列表总 token 数"""
        total = 0
        for msg in messages:
            total += self.count_message_tokens(msg)
        return total
    
    def estimate_system_prompt_tokens(self, system_prompt: str = None) -> int:
        """估算 system prompt 的 token 数"""
        if not system_prompt:
            return 0
        return self.count_tokens(system_prompt) + 3  # 额外 3 tokens 开销
    
    def ensure_context_fit(self, messages: List[Dict], 
                          system_prompt: str = None,
                          max_tokens: int = None,
                          reserved_tokens: int = 1000) -> List[Dict]:
        """
        确保上下文不超过限制
        
        Args:
            messages: 消息列表（按时间顺序，旧→新）
            system_prompt: System prompt（如果有）
            max_tokens: 最大 token 数（None=使用 model_context_size）
            reserved_tokens: 为响应预留的 tokens
            
        Returns:
            裁剪后的消息列表
        """
        max_tokens = max_tokens or self.model_context_size
        reserved_tokens = reserved_tokens or max_tokens * 0.1
        
        # System message 总是保留（如果有）
        system_message = None
        working_messages = []
        
        if messages and messages[0].get('role') == 'system':
            system_message = messages[0]
            working_messages = messages[1:]
        else:
            working_messages = messages[:]
        
        system_tokens = self.estimate_system_prompt_tokens(system_prompt)
        if system_message:
            system_tokens += self.count_message_tokens(system_message)
        
        current_tokens = system_tokens + self.count_messages_tokens(working_messages)
        
        # 如果已经超限，需要裁剪
        if current_tokens > max_tokens - reserved_tokens:
            self.stats['trim_operations'] += 1
            
            if self.strategy == 'preserve_recent':
                # 简单策略：保留最近 N 条
                working_messages = self._trim_preserve_recent(
                    working_messages, max_tokens, system_tokens, reserved_tokens
                )
            elif self.strategy == 'smart_crop':
                # 智能策略：考虑消息类型、重要性、时间
                working_messages = self._trim_smart_crop(
                    working_messages, max_tokens, system_tokens, reserved_tokens
                )
            elif self.strategy == 'aggressive':
                # 激进策略：从旧到新裁剪，直到符合限制
                working_messages = self._trim_aggressive(
                    working_messages, max_tokens, system_tokens, reserved_tokens
                )
            else:
                # 默认：保留最近
                working_messages = self._trim_preserve_recent(
                    working_messages, max_tokens, system_tokens, reserved_tokens
                )
        
        # 重新计算最终 token 数
        final_tokens = system_tokens + self.count_messages_tokens(working_messages)
        self.stats['total_tokens_processed'] += final_tokens
        
        # 构建最终消息列表
        result = []
        if system_message:
            result.append(system_message)
        elif system_prompt:
            result.append({'role': 'system', 'content': system_prompt})
        
        result.extend(working_messages)
        
        return result
    
    def _trim_preserve_recent(self, messages: List[Dict], max_tokens: int,
                              system_tokens: int, reserved_tokens: int) -> List[Dict]:
        """保留最近的策略"""
        target_tokens = max_tokens - system_tokens - reserved_tokens
        
        if target_tokens <= 0:
            return []  # 空间不足，清空
        
        # 从新到旧遍历，尽可能保留
        selected = []
        current_tokens = 0
        
        for msg in reversed(messages):
            msg_tokens = self.count_message_tokens(msg)
            if current_tokens + msg_tokens <= target_tokens:
                selected.insert(0, msg)  # 插入到开头
                current_tokens += msg_tokens
            else:
                self.stats['total_tokens_trimmed'] += msg_tokens
                continue
        
        return selected
    
    def _trim_aggressive(self, messages: List[Dict], max_tokens: int,
                         system_tokens: int, reserved_tokens: int) -> List[Dict]:
        """激进策略：先保留最重要的（system, user），再保留最新的"""
        if len(messages) <= 2:
            return messages
        
        # 优先级：system > user > assistant > tool
        priority = {'system': 4, 'user': 3, 'assistant': 2, 'tool': 1}
        
        # 计算每条消息的 token
        msg_tokens = [(i, msg, self.count_message_tokens(msg), 
                       priority.get(msg.get('role', 'assistant'), 0))
                      for i, msg in enumerate(messages)]
        
        # 按优先级降序（高优先级保留），相同 priority 按索引（新的优先）
        msg_tokens.sort(key=lambda x: (-x[3], -x[0]))
        
        target_tokens = max_tokens - system_tokens - reserved_tokens
        current_tokens = 0
        selected_indices = set()
        
        for idx, msg, tokens, prio in msg_tokens:
            if current_tokens + tokens <= target_tokens:
                selected_indices.add(idx)
                current_tokens += tokens
                self.stats['crop_decisions'].append({
                    'index': idx,
                    'role': msg.get('role'),
                    'tokens': tokens,
                    'priority': prio,
                    'kept': True
                })
            else:
                self.stats['total_tokens_trimmed'] += tokens
                self.stats['crop_decisions'].append({
                    'index': idx,
                    'role': msg.get('role'),
                    'tokens': tokens,
                    'priority': prio,
                    'kept': False
                })
        
        # 按原始顺序返回
        result = [msg for i, msg in enumerate(messages) if i in selected_indices]
        result.sort(key=lambda x: messages.index(x) if x in messages else -1)
        
        return result
    
    def _trim_smart_crop(self, messages: List[Dict], max_tokens: int,
                         system_tokens: int, reserved_tokens: int) -> List[Dict]:
        """
        智能裁剪策略 - 综合考量多种因素
        
        原则:
        1. 总是保留 system message
        2. 保留所有 user messages（用户指令是关键）
        3. 优先保留最近的对话
        4. 保留有工具结果的 messages（包含有用信息）
        5. 压缩重复的长 assistant 回复
        """
        target_tokens = max_tokens - system_tokens - reserved_tokens
        if target_tokens <= 0:
            return []
        
        # 分类消息
        must_keep = []  # 必须保留（如 system, 关键 user）
        candidates = []  # 可选
        
        for msg in messages:
            role = msg.get('role', '')
            content_len = len(msg.get('content', ''))
            
            if role == 'system':
                # System 必须保留（已单独处理）
                continue
            elif role == 'user':
                # User messages 尽量保留，除非空间特别紧张
                if content_len < 500:  # 短 user 消息必须保留
                    must_keep.append(msg)
                else:
                    candidates.append((msg, 'user_long', content_len))
            elif role == 'assistant':
                # Assistant 消息根据内容
                if 'tool_calls' in msg or content_len > 1000:
                    # 有工具调用或长回复，高优先级
                    candidates.append((msg, 'assistant_important', content_len))
                else:
                    candidates.append((msg, 'assistant_normal', content_len))
            else:
                # Tool 消息
                candidates.append((msg, 'tool', content_len))
        
        # 先加入必须保留的
        selected = must_keep[:]
        current_tokens = sum(self.count_message_tokens(m) for m in selected)
        
        # 按优先级排序候选：user_long > assistant_important > tool > assistant_normal
        priority_map = {'user_long': 4, 'assistant_important': 3, 'tool': 2, 'assistant_normal': 1}
        candidates.sort(key=lambda x: (priority_map.get(x[1], 0), -len(x[0].get('content', ''))), reverse=True)
        
        # 依次添加候选（最新的优先：因为是 reversed 遍历过的，所以需要重新按时间排序）
        # 实际上 candidates 已经是 reversed 顺序（新的在前），所以我们按这个顺序添加
        for msg, msg_type, content_len in candidates:
            tokens = self.count_message_tokens(msg)
            if current_tokens + tokens <= target_tokens:
                selected.insert(0, msg)  # 插入到最前（保持时间顺序）
                current_tokens += tokens
            else:
                self.stats['total_tokens_trimmed'] += tokens
        
        return selected
    
    def get_stats(self) -> Dict:
        """获取统计信息"""
        stats = self.stats.copy()
        stats['encoder_available'] = HAS_TIKTOKEN
        if self.stats['total_tokens_processed'] > 0:
            stats['trim_rate'] = (
                self.stats['total_tokens_trimmed'] / self.stats['total_tokens_processed']
            )
        else:
            stats['trim_rate'] = 0.0
        return stats
    
    def reset_stats(self):
        """重置统计"""
        self.stats = {k: 0 if isinstance(v, int) else [] for k, v in self.stats.items()}
    
    def validate_token_count(self, text: str) -> int:
        """
        验证 token 计数（对比 tiktoken 和估算）
        用于测试准确性
        """
        if not HAS_TIKTOKEN:
            return None
        
        exact = self.count_tokens(text)
        # 粗略估算
        rough = len(text) // 3 + 1
        
        return {
            'exact': exact,
            'rough': rough,
            'diff': abs(exact - rough),
            'accuracy': 1.0 - abs(exact - rough) / exact if exact > 0 else 0
        }
