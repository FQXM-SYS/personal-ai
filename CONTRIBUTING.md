# 贡献指南

感谢你对 Personal AI 项目的兴趣！我们欢迎各种形式的贡献。

## 如何贡献

### 报告 Bug

1. 在 [Issues](https://github.com/yourusername/personal-ai/issues) 中搜索是否已有相同问题
2. 如果没有，创建一个新的 Issue
3. 使用 Bug 报告模板，提供尽可能详细的信息

### 建议功能

1. 在 [Issues](https://github.com/yourusername/personal-ai/issues) 中搜索是否已有相同建议
2. 如果没有，创建一个新的 Issue
3. 使用功能请求模板

### 提交代码

1. Fork 项目
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建一个 Pull Request

## 开发环境设置

### 前置要求

- Python 3.11+
- Docker 和 Docker Compose
- Git

### 设置步骤

1. **克隆项目**
```bash
git clone https://github.com/yourusername/personal-ai.git
cd personal-ai
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 如果有开发依赖
```

4. **配置环境变量**
```bash
cp .env.example .env
# 编辑 .env 文件
```

5. **启动服务**
```bash
docker-compose up -d db redis
uvicorn app.main:app --reload
```

## 代码规范

### Python 代码风格

- 遵循 [PEP 8](https://peps.python.org/pep-0008/) 规范
- 使用 [Black](https://github.com/psf/black) 格式化代码
- 使用 [Ruff](https://github.com/astral-sh/ruff) 进行代码检查

### 提交信息规范

使用语义化的提交信息：

```
<type>(<scope>): <subject>

<body>

<footer>
```

类型（type）：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响代码运行的变更）
- `refactor`: 重构
- `perf`: 性能优化
- `test`: 测试
- `chore`: 构建过程或辅助工具的变更

示例：
```
feat(ai): 添加模型切换功能

- 支持小米、OpenAI、Anthropic 等多模型
- 实现模型自由切换 API
- 添加模型管理界面

Closes #123
```

### 代码审查

所有代码提交都需要经过代码审查：

1. 确保代码通过所有测试
2. 确保代码符合项目规范
3. 添加必要的注释
4. 更新相关文档

## 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行带覆盖率的测试
pytest --cov=app tests/

# 运行特定测试
pytest tests/test_api.py
```

### 编写测试

- 为新功能编写单元测试
- 为 Bug 修复编写回归测试
- 保持测试覆盖率在 80% 以上

## 文档

### 更新文档

- 代码变更时同步更新文档
- 使用清晰、简洁的语言
- 提供示例代码

### 文档结构

```
docs/
├── index.html          # 文档首页
├── api/               # API 文档
├── guides/            # 使用指南
└── development/       # 开发文档
```

## 发布流程

1. 更新版本号
2. 更新 CHANGELOG.md
3. 创建 Git Tag
4. GitHub Actions 自动构建和发布

## 行为准则

### 我们的承诺

为了营造一个开放和友好的环境，我们承诺：

- 尊重所有贡献者
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性暗示的语言或图像
- 恶意评论或人身攻击
- 公开或私下骚扰
- 未经许可发布他人的私人信息

## 联系方式

- Issues: [GitHub Issues](https://github.com/yourusername/personal-ai/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/personal-ai/discussions)

## 许可证

贡献即表示你同意你的贡献将在 [MIT 许可证](LICENSE) 下发布。