# Changelog

本项目的所有重要更改都将记录在此文件。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
并且本项目遵守 [语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 新增
- 初始项目结构
- 个人化 AI 功能
- 自我学习模块
- 用户画像系统
- 多渠道推送（企业微信、邮件、Telegram）
- 模型切换功能（小米、OpenAI、Anthropic）
- Obsidian 本地存储支持
- GitHub Actions CI/CD
- GitHub Pages 文档

### 变更
- 无

### 修复
- 无

### 移除
- 无

## [1.0.0] - 2026-05-31

### 新增
- 项目初始化
- FastAPI 后端框架
- PostgreSQL 数据库支持
- Redis 缓存支持
- JWT 认证
- API 文档
- Docker 部署支持
- 企业微信推送
- 定时任务调度
- 学习日志记录

---

## 版本说明

- **主版本号 (Major)**: 不兼容的 API 变更
- **次版本号 (Minor)**: 向后兼容的功能性新增
- **修订号 (Patch)**: 向后兼容的问题修正

## 如何更新

### Docker

```bash
docker-compose pull
docker-compose up -d
```

### 源码

```bash
git pull
pip install -r requirements.txt
alembic upgrade head
```