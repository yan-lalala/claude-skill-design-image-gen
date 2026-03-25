#!/bin/bash
set -e

SKILL_NAME="design-image-gen"
INSTALL_DIR="${HOME}/.claude/skills/${SKILL_NAME}"
REPO="https://github.com/YOUR_USERNAME/claude-skill-design-image-gen"

echo "📦 安装 ${SKILL_NAME} skill..."

# 检查依赖
if ! command -v git &>/dev/null; then
  echo "❌ 需要先安装 git"; exit 1
fi

# 安装 skill
rm -rf "$INSTALL_DIR"
git clone --depth=1 "$REPO" "$INSTALL_DIR"
echo "✅ Skill 已安装至 $INSTALL_DIR"

# 安装 Python 依赖
if command -v pip3 &>/dev/null; then
  pip3 install -q anthropic requests
  echo "✅ Python 依赖已安装"
elif command -v pip &>/dev/null; then
  pip install -q anthropic requests
  echo "✅ Python 依赖已安装"
else
  echo "⚠️  未找到 pip，请手动运行：pip install anthropic requests"
fi

echo ""
echo "🎉 安装完成！请配置 API Key："
echo ""
echo "   export ANTHROPIC_API_KEY='sk-ant-...'"
echo "   export JIMENG_API_KEY='your-jimeng-key'"
echo ""
echo "   👉 即梦 AI Key 申请：https://platform.jimeng.ai"
echo ""
echo "然后在 Claude Code 中说：'帮我生图：你的设计需求'"
