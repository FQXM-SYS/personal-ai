#!/bin/bash

# Personal AI - GitHub 初始化脚本

set -e

echo "🚀 初始化 GitHub 仓库..."

# 检查是否安装了 Git
if ! command -v git &> /dev/null; then
    echo "❌ Git 未安装，请先安装 Git"
    exit 1
fi

# 检查是否安装了 GitHub CLI
if ! command -v gh &> /dev/null; then
    echo "⚠️  GitHub CLI 未安装，将使用手动方式"
    USE_GH_CLI=false
else
    USE_GH_CLI=true
fi

# 初始化 Git 仓库
if [ ! -d ".git" ]; then
    echo "📁 初始化 Git 仓库..."
    git init
    git branch -M main
fi

# 创建 .gitignore（如果不存在）
if [ ! -f ".gitignore" ]; then
    echo "📝 创建 .gitignore..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
env/
ENV/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo

# Environment Variables
.env
.env.local
.env.*.local

# Database
*.db
*.sqlite
*.sqlite3

# Models
models/
*.bin
*.pt
*.pth
*.h5
*.hdf5

# Logs
logs/
*.log

# Docker
docker-compose.override.yml

# OS
.DS_Store
Thumbs.db

# Testing
.coverage
htmlcov/
.pytest_cache/
.mypy_cache/

# Temporary files
tmp/
temp/
*.tmp
EOF
fi

# 添加所有文件
echo "📦 添加文件到 Git..."
git add .

# 提交
echo "💾 创建初始提交..."
git commit -m "feat: 初始化 Personal AI 项目

- 个人化自我学习 AI 系统
- 支持多模型切换
- Obsidian 本地存储
- 企业微信推送
- GitHub Actions CI/CD"

# 创建 GitHub 仓库
if [ "$USE_GH_CLI" = true ]; then
    echo "🐙 创建 GitHub 仓库..."
    gh repo create personal-ai --public --source=. --remote=origin --push
else
    echo "📋 请手动创建 GitHub 仓库："
    echo "   1. 访问 https://github.com/new"
    echo "   2. 仓库名称: personal-ai"
    echo "   3. 选择公开或私有"
    echo "   4. 不要初始化 README、.gitignore 或 LICENSE"
    echo "   5. 创建后运行以下命令："
    echo ""
    echo "   git remote add origin https://github.com/YOUR_USERNAME/personal-ai.git"
    echo "   git push -u origin main"
fi

# 配置 Secrets 提示
echo ""
echo "🔑 配置 GitHub Secrets："
echo "   1. 打开仓库页面"
echo "   2. 进入 Settings > Secrets and variables > Actions"
echo "   3. 添加以下 Secrets："
echo "      - SECRET_KEY: JWT 签名密钥"
echo "      - XIAOMI_API_KEY: 小米模型 API Key"
echo "      - WECHAT_WEBHOOK_URL: 企业微信 Webhook URL"
echo ""

# 启用 GitHub Pages 提示
echo "📄 启用 GitHub Pages："
echo "   1. 进入 Settings > Pages"
echo "   2. Source 选择 'GitHub Actions'"
echo "   3. 保存设置"
echo ""

echo "✅ GitHub 初始化完成！"
echo ""
echo "📚 后续步骤："
echo "   1. 配置 GitHub Secrets"
echo "   2. 启用 GitHub Pages"
echo "   3. 推送代码触发 CI/CD"
echo "   4. 访问 https://YOUR_USERNAME.github.io/personal-ai"