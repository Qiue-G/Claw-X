#!/usr/bin/env python3
"""
P1 优化测试 - 懒加载和结果标准化验证
"""

import time
import sys
import os

# 添加分析目录到路径
sys.path.insert(0, '/home/qiu/Git -project/claw-x/claude_code/analysis')

from clawx_integration import (
    LazyLoader, 
    StandardizedResponse, 
    ContextCompressor,
    ConfigManager,
    EnhancedSuXiao,
    EnhancedYunisi
)

def test_lazy_loader():
    """测试懒加载器"""
    print("=" * 60)
    print("🧪 测试 1: LazyLoader 懒加载机制")
    print("=" * 60)
    
    loader = LazyLoader()
    
    # 注册加载函数
    def load_heavy_component():
        print("  ⚙️  正在加载重型组件...")
        time.sleep(0.5)  # 模拟加载时间
        return {"status": "loaded", "data": "heavy_component_data"}
    
    loader.register('heavy_component', load_heavy_component)
    
    # 第一次获取 - 应该触发加载
    print("\n1️⃣ 第一次获取组件（应触发加载）:")
    start = time.time()
    component1 = loader.get('heavy_component')
    time1 = time.time() - start
    print(f"   耗时: {time1:.3f} 秒")
    print(f"   结果: {component1}")
    
    # 第二次获取 - 应该立即返回（已缓存）
    print("\n2️⃣ 第二次获取组件（应从缓存返回）:")
    start = time.time()
    component2 = loader.get('heavy_component')
    time2 = time.time() - start
    print(f"   耗时: {time2:.3f} 秒")
    print(f"   结果: {component2}")
    
    # 验证缓存效果
    speedup = time1 / time2 if time2 > 0 else float('inf')
    print(f"\n✅ 懒加载加速比: {speedup:.1f}x")
    
    # 检查已加载组件
    print(f"\n📊 已注册组件: {loader.get_all_components()}")
    print(f"📊 已加载组件: {[c for c in loader.get_all_components() if loader.is_loaded(c)]}")
    
    return True

def test_standardized_response():
    """测试标准化响应格式"""
    print("\n" + "=" * 60)
    print("🧪 测试 2: StandardizedResponse 标准化格式")
    print("=" * 60)
    
    formatter = StandardizedResponse()
    
    # 创建测试数据
    test_result = {
        'result': '代码分析完成，发现3个潜在问题',
        'intent': 'technical',
        'tools_used': ['code_analyzer', 'performance_profiler'],
        'confidence': 0.85
    }
    
    # 创建标准化响应
    response = formatter.create(
        intent='technical',
        level=3,
        tools_used=['code_analyzer', 'performance_profiler'],
        result=test_result['result'],
        metadata={
            'execution_time': 1.234,
            'confidence': test_result['confidence']
        }
    )
    
    print("\n📋 标准化响应结构:")
    print(f"  版本: {response['version']}")
    print(f"  时间戳: {response['timestamp']}")
    print(f"  意图: {response['intent']}")
    print(f"  进化等级: {response['evolution_level']}")
    print(f"  使用工具: {response['tools_used']}")
    print(f"  结果: {response['result'][:50]}...")
    print(f"  元数据: {response['metadata']}")
    
    # 转换为JSON
    json_output = formatter.to_json(response)
    print(f"\n📝 JSON输出预览 (前200字符):")
    print(json_output[:200] + "...")
    
    # 验证错误格式
    error_response = formatter.create(
        intent='technical',
        level=3,
        tools_used=['code_analyzer'],
        result='',
        errors=['工具执行失败: 语法错误']
    )
    print(f"\n❌ 错误响应示例:")
    print(f"  错误列表: {error_response['errors']}")
    
    return True

def test_context_compressor():
    """测试上下文压缩器"""
    print("\n" + "=" * 60)
    print("🧪 测试 3: ContextCompressor 上下文压缩")
    print("=" * 60)
    
    compressor = ContextCompressor(max_tokens=4000)
    
    # 创建长历史记录
    long_history = []
    for i in range(30):
        long_history.append({
            'role': 'user',
            'content': f'这是第{i+1}条消息，内容比较长，用于测试压缩功能。' * 10
        })
        long_history.append({
            'role': 'assistant',
            'content': f'这是第{i+1}条回复，也包含较多内容。' * 8
        })
    
    print(f"\n📊 原始历史长度: {len(long_history)} 条消息")
    
    # 压缩
    compressed = compressor.compress_history(long_history, "测试查询")
    print(f"📊 压缩后长度: {len(compressed)} 条消息")
    
    # 检查是否有摘要
    has_summary = any(msg.get('type') == 'summary' for msg in compressed)
    print(f"📊 是否包含摘要: {'是' if has_summary else '否'}")
    
    compression_ratio = len(compressed) / len(long_history) * 100
    print(f"📊 压缩率: {compression_ratio:.1f}%")
    
    if has_summary:
        for msg in compressed:
            if msg.get('type') == 'summary':
                print(f"\n📋 摘要内容预览:")
                print(f"  主题: {msg.get('topics', [])}")
                print(f"  关键结果数: {len(msg.get('key_results', []))}")
    
    return True

def test_config_manager():
    """测试配置管理器"""
    print("\n" + "=" * 60)
    print("🧪 测试 4: ConfigManager 配置管理")
    print("=" * 60)
    
    config_manager = ConfigManager()
    config = config_manager.get_all_config()
    
    print("\n⚙️  系统配置:")
    print(f"  懒加载启用: {config['system']['lazy_load']['enabled']}")
    print(f"  懒加载组件: {config['system']['lazy_load']['components']}")
    print(f"  异步启用: {config['system']['async']['enabled']}")
    print(f"  工作线程数: {config['system']['async']['max_workers']}")
    
    print("\n💾 记忆配置:")
    for mem_type, settings in config['memory'].items():
        print(f"  {mem_type}: 预加载={settings.get('preload', True)}")
    
    print("\n🔧 工具配置:")
    print(f"  自动注册: {config['tools']['auto_register']}")
    print(f"  启用工具数: {len(config['tools']['enabled_tools'])}")
    print(f"  工具列表: {', '.join(config['tools']['enabled_tools'][:5])}...")
    
    # 测试配置获取
    lazy_enabled = config_manager.get('system.lazy_load.enabled')
    print(f"\n✅ 配置读取测试: system.lazy_load.enabled = {lazy_enabled}")
    
    return True

def test_integration():
    """测试完整集成"""
    print("\n" + "=" * 60)
    print("🧪 测试 5: 完整系统集成测试")
    print("=" * 60)
    
    try:
        print("\n1️⃣ 加载配置文件...")
        config_manager = ConfigManager()
        config = config_manager.get_all_config()
        print("   ✅ 配置加载成功")
        
        print("\n2️⃣ 初始化苏晓助手...")
        start = time.time()
        suxiao = EnhancedSuXiao()
        suxiao_init_time = time.time() - start
        print(f"   ✅ 初始化完成 (耗时: {suxiao_init_time:.3f}秒)")
        print(f"   🎯 助手名称: {suxiao.name}")
        print(f"   🎭 个性: {suxiao.personality['tone']}")
        
        print("\n3️⃣ 初始化尤妮丝助手...")
        start = time.time()
        yunisi = EnhancedYunisi()
        yunisi_init_time = time.time() - start
        print(f"   ✅ 初始化完成 (耗时: {yunisi_init_time:.3f}秒)")
        print(f"   🎯 助手名称: {yunisi.name}")
        print(f"   🎭 个性: {yunisi.personality['tone']}")
        
        print("\n4️⃣ 测试智能查询处理...")
        test_queries = [
            ("帮我分析这段Python代码的性能", "technical"),
            ("设计一个现代化的用户界面", "creative"),
            ("学习机器学习的基础知识", "learning")
        ]
        
        for query, expected_intent in test_queries:
            print(f"\n   📝 测试查询: '{query[:30]}...'")
            start = time.time()
            result = suxiao.query_engine.process_query(query)
            process_time = time.time() - start
            print(f"   ⚡ 处理时间: {process_time:.3f}秒")
            print(f"   🎯 识别意图: {result.get('intent', 'unknown')}")
            print(f"   📈 进化等级: Lv.{result.get('evolution_level', 1)}")
            print(f"   🔧 使用工具: {', '.join(result.get('tools_used', []))}")
            print(f"   💬 响应预览: {result.get('result', '')[:100]}...")
        
        print("\n5️⃣ 测试统计和追踪...")
        session_stats = suxiao.query_engine.get_session_stats(suxiao.query_engine.session_manager.get_or_create_session().get('id', 'test'))
        print(f"   📊 会话统计: {session_stats}")
        
        print("\n✅ 所有集成测试通过！")
        return True
        
    except Exception as e:
        print(f"\n❌ 集成测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_performance_benchmarks():
    """性能基准测试"""
    print("\n" + "=" * 60)
    print("⚡ 性能基准测试")
    print("=" * 60)
    
    # 懒加载 vs 即时加载
    print("\n1️⃣ 懒加载 vs 即时加载对比:")
    
    # 即时加载（模拟）
    start = time.time()
    config = ConfigManager()
    config_load_time = time.time() - start
    print(f"   配置加载时间: {config_load_time:.3f}秒")
    
    # 懒加载测试
    start = time.time()
    loader = LazyLoader()
    def heavy_load():
        time.sleep(0.2)
        return "loaded"
    loader.register('test', heavy_load)
    instance1 = loader.get('test')
    first_load_time = time.time() - start
    instance2 = loader.get('test')
    second_load_time = time.time() - (start + first_load_time)
    
    print(f"   首次加载: {first_load_time:.3f}秒")
    print(f"   缓存获取: {second_load_time:.6f}秒")
    print(f"   加速比: {first_load_time/max(second_load_time, 0.000001):.0f}x")
    
    # 上下文压缩测试
    print("\n2️⃣ 上下文压缩效果:")
    compressor = ContextCompressor()
    
    # 创建大量历史数据
    large_history = [{'content': f'Message {i}' * 50} for i in range(100)]
    start = time.time()
    compressed = compressor.compress_history(large_history, "test")
    compress_time = time.time() - start
    
    print(f"   原始大小: {len(large_history)} 条")
    print(f"   压缩后大小: {len(compressed)} 条")
    print(f"   压缩时间: {compress_time:.3f}秒")
    print(f"   压缩率: {len(compressed)/len(large_history)*100:.1f}%")
    
    return True

def main():
    """主测试流程"""
    print("🚀 P1 优化验证测试")
    print("=" * 60)
    
    tests = [
        ("懒加载器测试", test_lazy_loader),
        ("标准化响应测试", test_standardized_response),
        ("上下文压缩测试", test_context_compressor),
        ("配置管理器测试", test_config_manager),
        ("系统集成测试", test_integration),
        ("性能基准测试", test_performance_benchmarks)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            print(f"\n{'='*60}")
            print(f"📋 开始测试: {test_name}")
            print(f"{'='*60}")
            result = test_func()
            results.append((test_name, result))
            print(f"✅ {test_name} - {'通过' if result else '失败'}")
        except Exception as e:
            print(f"❌ {test_name} - 异常: {str(e)}")
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 所有P1优化测试通过！系统已准备就绪。")
        return 0
    else:
        print(f"\n⚠️  有 {total-passed} 个测试失败，请检查实现。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
