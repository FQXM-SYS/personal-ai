# Personal AI - 个人化自我学习 AI 系统

[![CI/CD](https://github.com/yourusername/personal-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/personal-ai/actions/workflows/ci.yml)
[![GitHub Pages](https://github.com/yourusername/personal-ai/actions/workflows/deploy.yml/badge.svg)](https://yourusername.github.io/personal-ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

一个开源的个人化 AI 系统，能够从用户交互中学习，建立用户画像，并定期推送个性化信息。

## ✨ 特性

- 🤖 **个人化 AI** - 基于用户偏好提供定制化响应
- 📚 **自我学习** - 从交互中学习用户偏好和行为模式
- 📊 **用户画像** - 自动构建和更新用户画像
- 📱 **多渠道推送** - 支持企业微信、邮件、Telegram 推送
- 🔄 **模型切换** - 支持小米、OpenAI、Anthropic 等多模型自由切换
- 📝 **Obsidian 存储** - 使用 Obsidian 本地 Markdown 文件存储数据
- 🔒 **隐私优先** - 数据本地存储，保护用户隐私
- 🐳 **易于部署** - Docker 一键部署

## 🏗️ 架构

```
┌─────────────────────────────────────────┐
│              用户交互层                  │
│  (Web/App/API)                          │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│            AI 推理引擎                   │
│  - 个人化模型                           │
│  - 上下文记忆                           │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│          自我学习模块                    │
│  - 用户行为分析                         │
│  - 增量训练                             │
│  - 偏好更新                             │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│          信息推送系统                    │
│  - 定时任务                             │
│  - 智能推荐                             │
│  - 多渠道推送                           │
└─────────────────────────────────────────┘
```

## 🚀 快速开始

### 前置要求

- Docker 和 Docker Compose
- Python 3.11+ (本地开发)
- Git
- GitHub 账号

### 方式一：GitHub 云端运行（推荐）

1. **Fork 或克隆项目**
```bash
git clone https://github.com/yourusername/personal-ai.git
cd personal-ai
```

2. **初始化 GitHub 仓库**
```bash
# Linux/Mac
chmod +x scripts/init-github.sh
./scripts/init-github.sh

# Windows
scripts\init-github.bat
```

3. **配置 GitHub Secrets**
   - 打开仓库页面
   - 进入 Settings > Secrets and variables > Actions
   - 添加以下 Secrets：
     - `SECRET_KEY`: JWT 签名密钥
     - `XIAOMI_API_KEY`: 小米模型 API Key
     - `WECHAT_WEBHOOK_URL`: 企业微信 Webhook URL

4. **启用 GitHub Pages**
   - 进入 Settings > Pages
   - Source 选择 "GitHub Actions"

5. **推送代码触发 CI/CD**
```bash
git add .
git commit -m "feat: 配置个人设置"
git push origin main
```

6. **访问应用**
   - API 文档: `https://yourusername.github.io/personal-ai`
   - GitHub Actions: 自动运行测试和部署

### 方式二：本地 Docker 部署

1. **克隆项目**
```bash
git clone https://github.com/yourusername/personal-ai.git
cd personal-ai
```

2. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件，配置您的设置
```

3. **配置说明**
   - `XIAOMI_API_KEY`: 小米模型 API Key
   - `WECHAT_WEBHOOK_URL`: 企业微信 Webhook 地址
   - `OBSIDIAN_VAULT_PATH`: Obsidian 仓库路径
   - `DEFAULT_MODEL`: 默认使用的模型

4. **启动服务**
```bash
# Linux/Mac
chmod +x scripts/start.sh
./scripts/start.sh

# Windows
scripts\start.bat
```

5. **访问 API**
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health
- 模型管理: http://localhost:8000/api/v1/models

### 本地开发

1. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置数据库**
```bash
# 启动 PostgreSQL 和 Redis
docker-compose up -d db redis
```

4. **运行应用**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📚 API 使用指南

### 1. 用户注册

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "email": "your@email.com",
    "password": "your_password"
  }'
```

### 2. 用户登录

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'
```

响应示例:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. AI 查询

```bash
curl -X POST "http://localhost:8000/api/v1/ai/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "请介绍一下 Python 编程语言",
    "use_memory": true
  }'
```

### 4. 获取用户画像

```bash
curl -X GET "http://localhost:8000/api/v1/learning/profile" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 5. 获取每日摘要

```bash
curl -X GET "http://localhost:8000/api/v1/learning/daily-summary" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 6. 模型切换

**获取可用模型列表:**
```bash
curl -X GET "http://localhost:8000/api/v1/models" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**获取当前模型:**
```bash
curl -X GET "http://localhost:8000/api/v1/models/current" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**切换模型:**
```bash
curl -X POST "http://localhost:8000/api/v1/models/switch/xiaomi-7b" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**使用指定模型查询:**
```bash
curl -X POST "http://localhost:8000/api/v1/ai/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "query": "你好，请介绍一下自己",
    "use_memory": true
  }'
```

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `APP_NAME` | 应用名称 | PersonalAI |
| `DEBUG` | 调试模式 | true |
| `SECRET_KEY` | JWT 密钥 | 需要修改 |
| `DATABASE_TYPE` | 数据库类型 | obsidian |
| `OBSIDIAN_VAULT_PATH` | Obsidian 仓库路径 | - |
| `XIAOMI_API_KEY` | 小米模型 API Key | - |
| `DEFAULT_MODEL` | 默认模型 | xiaomi-megrez |
| `WECHAT_WEBHOOK_URL` | 企业微信 Webhook | - |

### 支持的模型

| 模型 ID | 名称 | 提供商 | 说明 |
|---------|------|--------|------|
| `xiaomi-megrez` | 小米 Megrez | 小米 | 小米自研大模型，适合通用对话 |
| `xiaomi-7b` | 小米 7B | 小米 | 轻量级模型，响应速度快 |
| `gpt-3.5-turbo` | GPT-3.5 Turbo | OpenAI | OpenAI 模型，需要 API Key |
| `gpt-4` | GPT-4 | OpenAI | OpenAI 高级模型 |
| `claude-3-sonnet` | Claude 3 Sonnet | Anthropic | Anthropic 模型 |
| `local-model` | 本地模型 | Local | 本地运行的模型，无需网络 |

### 数据存储

系统支持两种存储方式：

1. **Obsidian 本地存储** (默认)
   - 数据保存为 Markdown 文件
   - 可在 Obsidian 中直接查看和编辑
   - 无需额外数据库服务

2. **PostgreSQL 数据库**
   - 设置 `DATABASE_TYPE=postgresql`
   - 配置 `DATABASE_URL`

### 推送配置

#### 企业微信
1. 创建企业微信群机器人
2. 获取 Webhook URL
3. 配置 `WECHAT_WEBHOOK_URL`

#### 邮件
1. 配置 SMTP 服务器信息
2. 对于 Gmail，需要创建应用密码

#### Telegram
1. 创建 Telegram Bot
2. 获取 Bot Token 和 Chat ID
3. 配置 `TELEGRAM_BOT_TOKEN` 和 `TELEGRAM_CHAT_ID`

## 🧪 测试

```bash
# 运行测试
pytest tests/

# 运行带覆盖率的测试
pytest --cov=app tests/
```

## 📁 项目结构

```
personal-ai/
├── .github/                    # GitHub 配置
│   ├── workflows/             # GitHub Actions
│   │   ├── ci.yml            # CI/CD 流水线
│   │   └── deploy.yml        # 部署工作流
│   ├── ISSUE_TEMPLATE/        # Issue 模板
│   ├── pull_request_template.md # PR 模板
│   └── SECRETS.md            # Secrets 配置指南
├── app/                       # 应用代码
│   ├── api/                  # API 路由
│   ├── core/                 # 核心配置
│   ├── db/                   # 数据库模型
│   ├── learning/             # 自我学习模块
│   ├── models/               # 数据模型
│   ├── push/                 # 推送服务
│   └── services/             # 业务服务
├── config/                    # 环境配置
├── docs/                      # GitHub Pages 文档
├── scripts/                   # 启动脚本
├── tests/                     # 测试代码
├── docker-compose.yml         # Docker 配置
├── Dockerfile                 # Docker 镜像
├── CONTRIBUTING.md            # 贡献指南
├── CHANGELOG.md               # 更新日志
└── README.md                  # 项目说明
```
personal-ai/
├── app/                    # 应用代码
│   ├── api/               # API 路由
│   ├── core/              # 核心配置
│   ├── db/                # 数据库模型
│   ├── learning/          # 自我学习模块
│   ├── models/            # Pydantic 模型
│   ├── push/              # 推送服务
│   ├── services/          # 业务服务
│   └── main.py            # 主入口
├── config/                # 配置文件
├── scripts/               # 启动脚本
├── tests/                 # 测试代码
├── docker-compose.yml     # Docker 配置
├── Dockerfile             # Docker 镜像
├── requirements.txt       # Python 依赖
└── README.md              # 项目说明
```

## 🤝 贡献

欢迎贡献！请遵循以下步骤：

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [Transformers](https://huggingface.co/docs/transformers/) - AI 模型
- [SQLAlchemy](https://www.sqlalchemy.org/) - ORM
- [APScheduler](https://apscheduler.readthedocs.io/) - 任务调度
- [GitHub Actions](https://github.com/features/actions) - CI/CD
- [Obsidian](https://obsidian.md/) - 知识管理

## 📞 联系方式

- 项目主页: https://github.com/yourusername/personal-ai
- 文档: https://yourusername.github.io/personal-ai
- 问题反馈: https://github.com/yourusername/personal-ai/issues
- 讨论区: https://github.com/yourusername/personal-ai/discussions