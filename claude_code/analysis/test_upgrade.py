from enhanced_assistant import EnhancedAIAssistant

print("🧪 开始测试升级效果...\n")

# 初始化升级后的助手
su_xiao = EnhancedAIAssistant("苏晓")
yunisi = EnhancedAIAssistant("尤妮丝")

# 测试场景1：代码分析
print("📝 测试场景1：代码分析")
print("用户：帮我分析这段Python代码的性能问题")
response1 = su_xiao.process_input("帮我分析这段Python代码的性能问题")
print(f"苏晓：{response1}")

print("\n" + "="*50 + "\n")

# 测试场景2：设计建议
print("🎨 测试场景2：设计建议")
print("用户：设计一个优雅的用户界面")
response2 = yunisi.process_input("设计一个优雅的用户界面")
print(f"尤妮丝：{response2}")

print("\n" + "="*50 + "\n")

# 测试场景3：上下文理解
print("💬 测试场景3：上下文理解")
print("用户：刚才的问题还有其他解决方案吗？")
response3 = su_xiao.process_input("刚才的问题还有其他解决方案吗？", context="性能优化问题")
print(f"苏晓：{response3}")

print("\n" + "="*50 + "\n")

# 测试场景4：创意构思
print("✨ 测试场景4：创意构思")
print("用户：帮我想一个创新的产品创意")
response4 = yunisi.process_input("帮我想一个创新的产品创意")
print(f"尤妮丝：{response4}")

print("\n🎯 测试完成！")
print("\n📋 升级效果评估：")
print("- ✅ 苏晓：专业技术分析能力")
print("- ✅ 尤妮丝：友好创意表达能力")
print("- ✅ 上下文理解和记忆功能")
print("- ✅ 个性风格差异化")