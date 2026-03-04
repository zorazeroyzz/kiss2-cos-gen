---
name: qq-bot
description: 通过 Lagrange 连接 QQ 机器人，支持收发消息、群聊管理、好友操作。使用场景：(1) 启动/停止 Lagrange QQ 协议端 (2) 发送 QQ 消息（私聊/群聊） (3) 接收和处理 QQ 消息 (4) 群管功能（踢人、禁言、群公告） (5) 查询好友/群列表。需要配合 Lagrange 协议端使用。
---

# QQ 机器人 Skill

通过 Lagrange 实现 QQ 机器人功能，支持 OneBot v11 协议。

## 前置要求

1. **.NET 8.0+** - Lagrange 运行所需
2. **QQ 号** - 用于登录机器人
3. **Lagrange 协议端** - 会自动下载

## 快速开始

### 1. 初始化配置

```bash
# 配置 QQ 号和签名服务器（可选）
openclaw config set qqbot.uin YOUR_QQ_NUMBER
openclaw config set qqbot.sign_server https://sign.example.com  # 可选
```

### 2. 启动 Lagrange

```bash
# 首次运行会自动下载 Lagrange
qq-bot start
```

### 3. 扫码登录

启动后会显示二维码，用手机 QQ 扫码登录。

### 4. 发送消息

```bash
# 发送私聊消息
qq-bot send private 123456789 "你好呀"

# 发送群消息
qq-bot send group 987654321 "大家好"
```

## 配置项

| 配置键 | 说明 | 默认值 |
|--------|------|--------|
| `qqbot.uin` | QQ 号 | - |
| `qqbot.password` | QQ 密码（可选，推荐扫码） | - |
| `qqbot.http_host` | HTTP 监听地址 | 127.0.0.1 |
| `qqbot.http_port` | HTTP 端口 | 3000 |
| `qqbot.ws_port` | WebSocket 端口 | 3001 |
| `qqbot.sign_server` | 签名服务器地址 | - |
| `qqbot.data_dir` | Lagrange 数据目录 | ./lagrange-data |

## 可用命令

### 启动/停止

```bash
qq-bot start [--daemon]     # 启动 Lagrange（--daemon 后台运行）
qq-bot stop                 # 停止 Lagrange
qq-bot status               # 查看运行状态
qq-bot restart              # 重启
```

### 消息发送

```bash
# 私聊
qq-bot send private <user_id> <message>

# 群聊
qq-bot send group <group_id> <message>

# 支持 CQ 码
qq-bot send group 123456 "[CQ:at,qq=all] 公告"
```

### 信息查询

```bash
qq-bot get-friends          # 获取好友列表
qq-bot get-groups           # 获取群列表
qq-bot get-group-members <group_id>  # 获取群成员
```

### 群管功能

```bash
qq-bot group-kick <group_id> <user_id> [reason]   # 踢人
qq-bot group-ban <group_id> <user_id> <minutes>   # 禁言（0 取消）
qq-bot group-set-admin <group_id> <user_id>       # 设置管理员
qq-bot group-send-notice <group_id> <content>     # 发群公告
```

## OneBot HTTP API

直接调用底层 API：

```bash
# 获取登录信息
curl http://127.0.0.1:3000/get_login_info

# 发送消息
curl -X POST http://127.0.0.1:3000/send_msg \
  -H "Content-Type: application/json" \
  -d '{"message_type":"private","user_id":123456,"message":"你好"}'
```

## 事件监听

WebSocket 地址：`ws://127.0.0.1:3001/`

支持的事件：
- `message.private` - 私聊消息
- `message.group` - 群消息
- `notice.group_increase` - 群成员增加
- `notice.group_decrease` - 群成员减少
- `request.friend` - 好友请求
- `request.group` - 群邀请

## 脚本使用

本 Skill 提供以下脚本：

| 脚本 | 用途 |
|------|------|
| `scripts/lagrange-manager.ps1` | 管理 Lagrange 启动/停止 |
| `scripts/onebot-api.ps1` | 调用 OneBot API |
| `scripts/config-template.json` | Lagrange 配置模板 |

## 故障排查

### 登录失败

1. 检查网络连接
2. 尝试更换签名服务器
3. 使用扫码登录代替密码

### 无法连接

```bash
# 检查端口占用
netstat -ano | findstr :3000

# 检查 Lagrange 是否在运行
qq-bot status
```

### 消息发送失败

1. 确认已扫码登录成功
2. 检查目标 QQ 是否已添加好友（私聊）
3. 检查机器人在群里（群聊）

## 参考资料

- Lagrange 项目：https://github.com/LagrangeDev/Lagrange.Core
- OneBot v11 协议：https://11.onebot.dev/
