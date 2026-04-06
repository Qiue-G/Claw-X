#!/bin/bash

# ClawX AI Assistant 技能安装脚本
# 用法：./install_skill.sh [OpenClaw 项目路径]

set -e

SKILL_NAME="clawx_assistant"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "============================================================"
echo "🔧 ClawX AI Assistant 技能安装工具"
echo "============================================================"
echo ""

# 确定目标路径
if [ -n "$1" ]; then
    TARGET_BASE="$1"
else
    # 尝试自动检测
    if [ -d "$HOME/Git -project/claw-x/.openclaw/skills" ]; then
        TARGET_BASE="$HOME/Git -project/claw-x/.openclaw/skills"
    elif [ -d "$HOME/.openclaw/skills" ]; then
        TARGET_BASE="$HOME/.openclaw/skills"
    else
        echo "❌ 错误：无法找到 OpenClaw skills 目录"
        echo ""
        echo "请指定目标路径："
        echo "  ./install_skill.sh /path/to/your/project/.openclaw/skills"
        exit 1
    fi
fi

TARGET_DIR="$TARGET_BASE/$SKILL_NAME"

echo "目标路径：$TARGET_DIR"
echo ""

# 检查是否已存在
if [ -d "$TARGET_DIR" ]; then
    echo "⚠️  技能已存在，是否覆盖？"
    echo "  路径：$TARGET_DIR"
    echo ""
    read -p "继续安装？(y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "安装已取消"
        exit 0
    fi
    
    # 备份旧版本
    echo "备份旧版本..."
    local backup_dir="$TARGET_DIR.backup.$(date +%Y%m%d_%H%M%S)"
    mv "$TARGET_DIR" "$backup_dir"
    echo "  备份到：$backup_dir"
    echo ""
fi

# 解压技能包
echo "安装技能..."
if [ -f "$SCRIPT_DIR/${SKILL_NAME}_v*_minimal.tar.gz" ]; then
    tar -xzf "$SCRIPT_DIR/${SKILL_NAME}_v*_minimal.tar.gz" -C "$TARGET_BASE"
elif [ -f "$SCRIPT_DIR/${SKILL_NAME}_v*_full.tar.gz" ]; then
    tar -xzf "$SCRIPT_DIR/${SKILL_NAME}_v*_full.tar.gz" -C "$TARGET_BASE"
else
    echo "❌ 错误：找不到技能包文件"
    exit 1
fi

echo "  ✅ 技能已解压到：$TARGET_DIR"
echo ""

# 设置权限
echo "设置权限..."
chmod 644 "$TARGET_DIR/.clawx-preinstalled.json"
chmod 755 "$TARGET_DIR/clawx_integration.py"
echo "  ✅ 权限已设置"
echo ""

# 验证安装
echo "验证安装..."
if [ -f "$TARGET_DIR/.clawx-preinstalled.json" ] && \
   [ -f "$TARGET_DIR/clawx_integration.py" ] && \
   [ -d "$TARGET_DIR/week5_enhancements" ]; then
    echo "  ✅ 文件完整性检查通过"
else
    echo "  ❌ 文件完整性检查失败"
    exit 1
fi
echo ""

# 完成
echo "============================================================"
echo "🎉 安装完成！"
echo "============================================================"
echo ""
echo "下一步："
echo "  1. 启动/重启 ClawX"
echo "  2. 在 ClawX 中输入：/reload-plugins"
echo "  3. 点击'技能'图标，找到'ClawX AI 助手'并启用"
echo "  4. 测试：/system_status"
echo ""
echo "如果遇到问题，请查看：$TARGET_DIR/PACKAGE.md"
echo ""

