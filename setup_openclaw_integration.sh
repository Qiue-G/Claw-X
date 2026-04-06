#!/bin/bash
#
# ClawX Week 1-10 集成脚本
# 自动将所有增强功能复制到 OpenClaw skills 目录
#
# 使用方法：
#   bash setup_openclaw_integration.sh
#
# 前置条件：
#   - 当前目录为 ClawX 开发根目录（包含 week5_enhancements 等）
#   - 目标：~/.openclaw/skills/clawx_assistant/
#

set -e

echo "=========================================="
echo " ClawX Week 1-10 OpenClaw 集成脚本"
echo "=========================================="

# 定义路径
DEV_ROOT="$(pwd)"
TARGET_DIR="${HOME}/.openclaw/skills/clawx_assistant"
BACKUP_DIR="${HOME}/.openclaw/skills/clawx_assistant.backup.$(date +%Y%m%d_%H%M%S)"

# 检查开发目录结构
echo "📁 检查开发目录..."
for d in week5_enhancements week6_enhancements week7_enhancements week9_enhancements week10_enhancements; do
    if [ ! -d "$DEV_ROOT/$d" ]; then
        echo "❌ 缺失目录: $d"
        exit 1
    fi
    echo "  ✅ $d"
done

if [ ! -f "$DEV_ROOT/claude_code/analysis/clawx_integration.py" ]; then
    echo "❌ 缺少主集成文件: clawx_integration.py"
    exit 1
fi

# 备份现有技能（如果存在）
if [ -d "$TARGET_DIR" ]; then
    echo "📦 备份现有技能..."
    mv "$TARGET_DIR" "$BACKUP_DIR"
    echo "  已备份到: $BACKUP_DIR"
fi

# 创建目标目录
echo "🔧 创建目标目录: $TARGET_DIR"
mkdir -p "$TARGET_DIR"

# 复制周模块
echo "📦 复制增强模块..."
for d in week5_enhancements week6_enhancements week7_enhancements week9_enhancements week10_enhancements; do
    cp -r "$DEV_ROOT/$d" "$TARGET_DIR/"
    echo "  ✅ $d"
done

# 复制主集成文件
echo "📦 复制主集成..."
cp "$DEV_ROOT/claude_code/analysis/clawx_integration.py" "$TARGET_DIR/"
echo "  ✅ clawx_integration.py"

# 复制集成指南（可选）
if [ -f "$DEV_ROOT/INTEGRATION_GUIDE.md" ]; then
    cp "$DEV_ROOT/INTEGRATION_GUIDE.md" "$TARGET_DIR/"
    echo "  ✅ INTEGRATION_GUIDE.md"
fi

# 设置权限
chmod -R 755 "$TARGET_DIR"

echo ""
echo "✅ 集成完成！"
echo ""
echo "📋 下一步："
echo "  1. 重启 OpenClaw 服务："
echo "     openclaw gateway restart"
echo ""
echo "  2. 验证加载："
echo "     openclaw skills list"
echo ""
echo "  3. 测试功能："
echo "     - /system_status 查看命令总数（应为 63）"
echo "     - \"从头实现一个 Flask 应用\" 测试路由"
echo ""
echo "  回滚（如需）："
echo "     rm -rf $TARGET_DIR"
echo "     mv $BACKUP_DIR $TARGET_DIR"
echo "     openclaw gateway restart"
echo ""
echo "=========================================="
