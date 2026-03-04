# DNS 配置指南

## 需要添加的 DNS 记录

在你的域名管理面板（如 Cloudflare、阿里云、腾讯云等）添加以下记录：

### 1. MX 记录（邮件路由）

| 类型 | 主机记录 | 记录值 | 优先级 | TTL |
|------|---------|--------|--------|-----|
| MX | @ | 122.51.0.151 | 10 | 自动 |
| MX | mail | 122.51.0.151 | 10 | 自动 |

> 将 `122.51.0.151` 替换为你的服务器公网 IP

### 2. A 记录

| 类型 | 主机记录 | 记录值 | TTL |
|------|---------|--------|-----|
| A | mail | 122.51.0.151 | 自动 |

### 3. SPF 记录（防垃圾邮件，可选）

| 类型 | 主机记录 | 记录值 | TTL |
|------|---------|--------|-----|
| TXT | @ | "v=spf1 mx ~all" | 自动 |

## 端口开放

确保服务器防火墙放行以下端口：
- **25**: SMTP 收信（必须）
- **8080**: API 服务（必须）
- **587**: SMTP Submission（可选）

## 验证配置

### 1. 检查 MX 记录
```bash
dig MX zorazeroyzz.top
# 或
nslookup -type=MX zorazeroyzz.top
```

### 2. 测试邮件接收
发送一封邮件到 `test@zorazeroyzz.top`，然后检查：
```bash
curl "http://你的服务器IP:8080/api/emails?mailbox=test@zorazeroyzz.top&admin_token=change-this-secret-key"
```

### 3. 测试 Gemini 注册
在 gemini-business2api 管理面板手动注册一个账号，查看是否能收到验证码。

## 常见问题

**Q: 云服务器 25 端口被封怎么办？**
A: 部分云厂商默认封锁 25 端口，需要：
1. 申请解封（如阿里云、腾讯云需要提交工单）
2. 或使用第三方邮件转发服务（如 Cloudflare Email Routing）

**Q: 如何修改 JWT Token？**
```bash
cd /opt/freemail-server
# 修改 docker-compose.yml 中的 JWT_SECRET
docker compose down
docker compose up -d
```

## 接口文档

服务启动后提供以下 API：

- `POST /api/generate?admin_token=xxx` - 创建新邮箱
- `GET /api/emails?mailbox=xxx&admin_token=xxx` - 获取邮件列表
- `GET /api/email/{id}?admin_token=xxx` - 获取邮件详情
- `GET /api/domains?admin_token=xxx` - 获取域名列表
- `GET /health` - 健康检查
