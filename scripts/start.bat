@echo off
REM Personal AI Windows 启动脚本

echo 🚀 启动 Personal AI 服务...

REM 检查 Docker 是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker 未安装，请先安装 Docker Desktop
    pause
    exit /b 1
)

REM 检查 Docker Compose 是否安装
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose 未安装，请先安装 Docker Compose
    pause
    exit /b 1
)

REM 检查 .env 文件
if not exist .env (
    echo ⚠️  .env 文件不存在，正在从示例创建...
    copy .env.example .env
    echo 📝 请编辑 .env 文件配置您的设置
)

REM 创建模型目录
if not exist models mkdir models

REM 启动服务
echo 🐳 启动 Docker 容器...
docker-compose up -d

REM 等待服务启动
echo ⏳ 等待服务启动...
timeout /t 10 /nobreak >nul

REM 检查服务状态
echo 📊 检查服务状态...
docker-compose ps

REM 测试健康检查
echo 🏥 测试健康检查...
curl -f http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ❌ 服务启动失败，请检查日志:
    docker-compose logs app
) else (
    echo ✅ 服务启动成功！
    echo.
    echo 🌐 访问地址:
    echo    - API 文档: http://localhost:8000/docs
    echo    - 健康检查: http://localhost:8000/health
    echo.
    echo 📚 使用说明:
    echo    1. 注册用户: POST /api/v1/auth/register
    echo    2. 登录获取 Token: POST /api/v1/auth/login
    echo    3. 使用 Token 访问 API
)

pause