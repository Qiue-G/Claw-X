#!/bin/bash

# ClawX AI Assistant 技能打包脚本
# 用法：./package_skill.sh [输出目录]

set -e

SKILL_NAME="clawx_assistant"
SKILL_VERSION="1.0.0"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${1:-${SCRIPT_DIR}/packages}"

echo "============================================================"
echo "📦 ClawX AI Assistant 技能打包工具"
echo "============================================================"
echo ""

# 创建输出目录
mkdir -p "$OUTPUT_DIR"

# 定义打包函数
create_package() {
    local package_type="$1"
    local include_files="$2"
    local output_file="$3"
    
    echo "创建 $package_type 包..."
    
    # 创建临时目录
    local temp_dir=$(mktemp -d)
    local temp_skill_dir="$temp_dir/$SKILL_NAME"
    mkdir -p "$temp_skill_dir"
    
    # 复制文件
    echo "  复制文件..."
    if [ "$include_files" = "all" ]; then
        cp -r "$SCRIPT_DIR"/* "$temp_skill_dir/"
        # 排除不需要打包的文件
        rm -rf "$temp_skill_dir/__pycache__"
        rm -rf "$temp_skill_dir"/*/__pycache__
        rm -rf "$temp_skill_dir"/packages
        rm -f "$temp_skill_dir"/*.pyc
    else
        # 最小安装包
        local files=(
            ".clawx-preinstalled.json"
            "SKILL.md"
            "clawx_integration.py"
            "load_all_patches.py"
            "week1_optimizations.py"
            "week3_enhancements.py"
            "persistent_session.py"
            "token_aware_context.py"
            "week5_enhancements"
            "week6_enhancements"
            "week7_enhancements"
            "week9_enhancements"
            "week10_enhancements"
        )
        
        for file in "${files[@]}"; do
            if [ -e "$SCRIPT_DIR/$file" ]; then
                cp -r "$SCRIPT_DIR/$file" "$temp_skill_dir/"
            fi
        done
    fi
    
    # 创建压缩包
    echo "  创建压缩包..."
    cd "$temp_dir"
    tar -czf "$output_file" "$SKILL_NAME"
    cd - > /dev/null
    
    # 清理临时目录
    rm -rf "$temp_dir"
    
    # 显示包大小
    local size=$(du -h "$output_file" | cut -f1)
    echo "  ✅ 完成：$output_file ($size)"
    echo ""
}

# 1. 完整包（包含所有文件和文档）
create_package \
    "完整安装包" \
    "all" \
    "$OUTPUT_DIR/${SKILL_NAME}_v${SKILL_VERSION}_full.tar.gz"

# 2. 最小包（仅必需文件）
create_package \
    "最小安装包" \
    "minimal" \
    "$OUTPUT_DIR/${SKILL_NAME}_v${SKILL_VERSION}_minimal.tar.gz"

# 3. 创建安装脚本
echo "创建安装脚本..."
cat > "$OUTPUT_DIR/install_skill.sh" << 'INSTALL_SCRIPT'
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

INSTALL_SCRIPT

chmod +x "$OUTPUT_DIR/install_skill.sh"
echo "  ✅ 安装脚本已创建：$OUTPUT_DIR/install_skill.sh"
echo ""

# 创建校验和
echo "创建校验和..."
cd "$OUTPUT_DIR"
sha256sum ${SKILL_NAME}_v*.tar.gz > SHA256SUMS
echo "  ✅ 校验和文件已创建：SHA256SUMS"
cd - > /dev/null
echo ""

# 显示包列表
echo "============================================================"
echo "📦 打包完成！"
echo "============================================================"
echo ""
echo "生成的文件："
ls -lh "$OUTPUT_DIR"
echo ""
echo "安装说明："
echo "  方法 1: 使用安装脚本"
echo "    cd $OUTPUT_DIR"
echo "    ./install_skill.sh"
echo ""
echo "  方法 2: 手动解压"
echo "    tar -xzf ${SKILL_NAME}_v${SKILL_VERSION}_minimal.tar.gz -C /path/to/.openclaw/skills/"
echo ""
echo "  方法 3: 直接复制"
echo "    cp -r $SCRIPT_DIR /path/to/.openclaw/skills/$SKILL_NAME"
echo ""
