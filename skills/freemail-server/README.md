# Freemail 临时邮箱服务

基于 Python 的自托管临时邮箱，兼容 gemini-business2api。

## 功能

- 接收任意邮箱的邮件
- RESTful API 接口
- JWT Token 认证
- 多域名支持
- 邮件自动清理（保留24小时）
- 兼容 gemini-business2api 的 Freemail 协议

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/generate | 创建新邮箱 |
| GET | /api/emails | 获取邮件列表 |
| GET | /api/email/{id} | 获取单封邮件详情 |
| GET | /api/domains | 获取可用域名列表 |

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/zorazeroyzz/freemail-server.git
cd freemail-server

# 2. 配置域名（修改 docker-compose.yml 中的 DOMAIN）

# 3. 启动服务
docker-compose up -d

# 4. 获取 JWT Token
docker logs freemail-server | grep "JWT Token"
```

## 域名配置

1. 添加 MX 记录指向你的服务器：
   ```
   @    MX    10    your-server-ip.
   mail MX    10    your-server-ip.
   ```

2. 添加 A 记录：
   ```
   @    A     your-server-ip
   mail A     your-server-ip
   ```

3. 确保服务器的 25/587/8080 端口开放

## 与 Gemini B2API 集成

在 gemini-business2api 管理面板中设置：

```
临时邮箱提供商: freemail
Freemail API地址: http://your-server:8080
Freemail JWT Token: <从日志中获取>
Freemail 邮箱域名: zorazeroyzz.top
```

## License

MIT
