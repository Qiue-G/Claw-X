#!/usr/bin/env python3
"""
流式响应演示工具
展示如何实现支持流式执行的工具
"""

import time
import sys

class StreamDemoTool:
    """演示流式工具"""
    
    def stream_execute(self, parameters, context):
        """流式执行方法"""
        text = parameters.get('text', 'Hello World')
        delay = parameters.get('delay', 0.1)
        
        # 逐字输出
        for i, char in enumerate(text):
            yield {
                'chunk': char,
                'index': i,
                'done': i == len(text) - 1
            }
            time.sleep(delay)
    
    def execute(self, parameters, context):
        """普通执行方法（兼容）"""
        return {'result': parameters.get('text', 'Hello World')}

# 测试
if __name__ == "__main__":
    tool = StreamDemoTool()
    
    print("🔄 流式输出测试:")
    for chunk in tool.stream_execute({'text': 'Hello Streaming World!', 'delay': 0.05}, {}):
        if chunk['done']:
            print("\n✅ 完成")
        else:
            print(chunk['chunk'], end='', flush=True)
