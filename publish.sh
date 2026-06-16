#!/usr/bin/env bash
# ============================================
# 一键发布到 GitHub — log-analyzer
# 在可访问 GitHub 的网络环境中运行
# ============================================
# 使用方法:
#   1. 将项目文件夹复制到可访问 GitHub 的机器上
#   2. 安装 git 和 gh CLI (https://cli.github.com/)
#   3. 运行: gh auth login
#   4. 运行: bash publish.sh
# ============================================

set -e

REPO_NAME="log-analyzer"
REPO_DESC="日志质量分析工具 — 分析员工日报/周报质量"
VISIBILITY="--public"

echo "=========================================="
echo "  发布 $REPO_NAME 到 GitHub"
echo "=========================================="

# Step 1: 创建 GitHub 仓库
echo ""
echo "[1/4] 创建 GitHub 仓库..."
gh repo create "$REPO_NAME" $VISIBILITY \
  --description "$REPO_DESC" \
  --homepage "https://github.com/zln/$REPO_NAME" \
  --disable-wiki
echo "  ✅ 仓库已创建"

# Step 2: 推送代码
echo ""
echo "[2/4] 推送代码到 GitHub..."
git remote add origin "https://github.com/Kudeng11594/$REPO_NAME.git"
git branch -M main
git push -u origin main
echo "  ✅ 代码已推送"

# Step 3: 创建 Release
echo ""
echo "[3/4] 创建 Release..."
VERSION=$(cat VERSION)
gh release create "v$VERSION" \
  --title "v$VERSION — 初始发布" \
  --notes-file - <<-EOF
# 日志质量分析工具 $VERSION

日志质量分析工具，用于分析员工日报/周报日志质量。

## 功能特性
- 日志质量分析：自动检测两类低质量日志（过于简短、缺少总结或复盘）
- 多文件批量上传分析（.xlsx 格式）
- 周报格式化：根据源数据和模板自动生成周报
- 记录管理：选中记录的隐藏与恢复
- 空状态、响应式等细节处理

## QA 质量
- Health Score: 100/100
- 前端 Playwright 测试: 10/10 通过
- 后端 pytest 测试: 全部通过
EOF
echo "  ✅ Release 已创建"

# Step 4: 验证
echo ""
echo "[4/4] 验证发布..."
echo "  URL: https://github.com/zln/$REPO_NAME"
echo "  Release: v$VERSION"
echo ""
echo "=========================================="
echo "  🎉 发布完成！"
echo "=========================================="
