# GitHub Secrets 配置指南

## 必需的 Secrets

在 GitHub 仓库的 Settings > Secrets and variables > Actions 中配置以下 Secrets：

### 应用配置

| Secret 名称 | 说明 | 示例 |
|-------------|------|------|
| `SECRET_KEY` | JWT 签名密钥 | `your-super-secret-key-here` |
| `XIAOMI_API_KEY` | 小米模型 API Key | `tp-c38ix58ofhhoe55juz57oscee74vvex6ycglq9tdzp0vdswt` |

### 推送配置

| Secret 名称 | 说明 | 示例 |
|-------------|------|------|
| `WECHAT_WEBHOOK_URL` | 企业微信 Webhook URL | `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx` |

### 部署配置（可选）

| Secret 名称 | 说明 | 示例 |
|-------------|------|------|
| `STAGING_DEPLOY_KEY` | Staging 环境部署密钥 | SSH 密钥或 API Token |
| `PRODUCTION_DEPLOY_KEY` | Production 环境部署密钥 | SSH 密钥或 API Token |

## 配置步骤

1. 打开 GitHub 仓库页面
2. 点击 **Settings** 选项卡
3. 在左侧菜单选择 **Secrets and variables** > **Actions**
4. 点击 **New repository secret**
5. 输入 Secret 名称和值
6. 点击 **Add secret**

## 环境变量配置

在 **Settings** > **Secrets and variables** > **Actions** > **Variables** 中配置：

| Variable 名称 | 说明 | 示例 |
|---------------|------|------|
| `STAGING_URL` | Staging 环境 URL | `https://staging.your-domain.com` |
| `PRODUCTION_URL` | Production 环境 URL | `https://your-domain.com` |

## 安全提示

- ⚠️ **永远不要**在代码中硬编码 Secrets
- ⚠️ **永远不要**将 Secrets 提交到 Git 仓库
- ✅ 使用 `${{ secrets.SECRET_NAME }}` 引用 Secrets
- ✅ 定期轮换 Secrets
- ✅ 限制 Secrets 的访问权限