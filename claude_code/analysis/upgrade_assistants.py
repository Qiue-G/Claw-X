from enhanced_assistant import EnhancedAIAssistant

print("🚀 开始升级AI助手...")

# 升级二号苏晓
print("\n🔧 正在升级二号苏晓...")
su_xiao = EnhancedAIAssistant("苏晓")
su_xiao.memory_system.memory_compression = True
su_xiao.inference_optimizer.cache_manager.max_size = 1000

# 升级三号尤妮丝
print("\n🔧 正在升级三号尤妮丝...")
yunisi = EnhancedAIAssistant("尤妮丝")
yunisi.multimodal_system.enabled = True
yunisi.intent_system.context_manager.max_history = 20

print("\n🎉 AI助手升级完成！")
print("\n📊 升级详情：")
print("- 苏晓：增强记忆系统、推理加速器已启用")
print("- 尤妮丝：多模态系统、上下文管理器已优化")
print("\n💡 现在可以使用 test_upgrade.py 测试升级效果！")