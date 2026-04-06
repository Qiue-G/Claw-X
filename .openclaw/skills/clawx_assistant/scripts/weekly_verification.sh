#!/bin/bash
# ClawX 每周检验脚本

# 用法:
#   ./weekly_verification.sh [output_dir]
#
# 示例:
#   ./weekly_verification.sh
#   ./weekly_verification.sh /tmp/clawx_reports

set -e

# 配置
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUTPUT_DIR="${1:-$SCRIPT_DIR}"
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)
REPORT_FILE="$OUTPUT_DIR/WEEKLY_VERIFICATION_${TIMESTAMP}.md"

echo "========================================"
echo "  ClawX 每周检验脚本"
echo "========================================"
echo ""
echo "📅 时间: $(date)"
echo "📂 目录：$SCRIPT_DIR"
echo "📁 输出：$OUTPUT_DIR"
echo ""

# 检查 Python 脚本是否存在
if [ ! -f "$SCRIPT_DIR/verify_all_weeks_v2.py" ]; then
    echo "❌ 错误：verify_all_weeks_v2.py 不存在"
    exit 1
fi

# 运行检验脚本
echo "🔍 运行检验脚本..."
python3 "$SCRIPT_DIR/verify_all_weeks_v2.py" > "$REPORT_FILE" 2>&1

if [ $? -eq 0 ]; then
    echo "✅ 检验完成"
    echo ""
    echo "📄 报告已生成：$REPORT_FILE"
    echo ""
    
    # 显示摘要
    echo "📊 检验摘要:"
    grep -A 5 "## 📊 Week 实现状态总览" "$REPORT_FILE" | head -10
    echo ""
    
    # 显示总结
    echo "📝 总结:"
    grep -A 10 "## 📝 总结" "$REPORT_FILE" | head -15
    echo ""
    
    echo "========================================"
    echo "  ✅ 检验成功完成"
    echo "========================================"
else
    echo "❌ 检验失败"
    exit 1
fi
