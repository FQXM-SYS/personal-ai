#!/bin/bash

# Personal AI 启动脚本

set -e

echo "🚀 启动 Personal AI 服务..."

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

# 检查 Docker Compose 是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 检查 .env 文件
if [ ! -f .env ]; then
    echo "⚠️  .env 文件不存在，正在从示例创建..."
    cp .env.example .env
    echo "📝 请编辑 .env 文件配置您的设置"
fi

# 创建模型目录
mkdir -p models

# 启动服务
echo "🐳 启动 Docker 容器..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "📊 检查服务状态..."
docker-compose ps

# 测试健康检查
echo "🏥 测试健康检查..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ 服务启动成功！"
    echo ""
    echo "🌐 访问地址:"
    echo "   - API 文档: http://localhost:8000/docs"
    echo "   - 健康检查: http://localhost:8000/health"
    echo ""
    echo "📚 使用说明:"
    echo "   1. 注册用户: POST /api/v1/auth/register"
    echo "   2. 登录获取 Token: POST /api/v1/auth/login"
    echo "   3. 使用 Token 访问 API"
else
    echo "❌ 服务启动失败，请检查日志:"
    docker-compose logs app
fi