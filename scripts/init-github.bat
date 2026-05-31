@echo off
REM Personal AI - GitHub 初始化脚本 (Windows)

echo 🚀 初始化 GitHub 仓库...

REM 检查 Git 是否安装
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git 未安装，请先安装 Git
    pause
    exit /b 1
)

REM 初始化 Git 仓库
if not exist .git (
    echo 📁 初始化 Git 仓库...
    git init
    git branch -M main
)

REM 添加所有文件
echo 📦 添加文件到 Git...
git add .

REM 提交
echo 💾 创建初始提交...
git commit -m "feat: 初始化 Personal AI 项目"

REM 提示手动创建 GitHub 仓库
echo.
echo 📋 请手动创建 GitHub 仓库：
echo    1. 访问 https://github.com/new
echo    2. 仓库名称: personal-ai
echo    3. 选择公开或私有
echo    4. 不要初始化 README、.gitignore 或 LICENSE
echo    5. 创建后运行以下命令：
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/personal-ai.git
echo    git push -u origin main
echo.

REM 配置 Secrets 提示
echo 🔑 配置 GitHub Secrets：
echo    1. 打开仓库页面
echo    2. 进入 Settings ^> Secrets and variables ^> Actions
echo    3. 添加以下 Secrets：
echo       - SECRET_KEY: JWT 签名密钥
echo       - XIAOMI_API_KEY: 小米模型 API Key
echo       - WECHAT_WEBHOOK_URL: 企业微信 Webhook URL
echo.

REM 启用 GitHub Pages 提示
echo 📄 启用 GitHub Pages：
echo    1. 进入 Settings ^> Pages
echo    2. Source 选择 'GitHub Actions'
echo    3. 保存设置
echo.

echo ✅ GitHub 初始化完成！
echo.
echo 📚 后续步骤：
echo    1. 配置 GitHub Secrets
echo    2. 启用 GitHub Pages
echo    3. 推送代码触发 CI/CD
echo    4. 访问 https://YOUR_USERNAME.github.io/personal-ai

pause