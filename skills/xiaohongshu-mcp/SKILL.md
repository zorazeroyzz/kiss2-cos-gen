# 小红书 MCP (xiaohongshu-mcp)

基于 Model Context Protocol (MCP) 的小红书自动化工具，使用 Playwright 实现。

## 安装状态

✅ 已安装
- 安装路径: `/root/.nvm/versions/node/v22.22.0/lib/node_modules/xiaohongshu-mcp/`
- 可执行文件: `/usr/local/bin/xiaohongshu-mcp`

## 配置文件位置

- mcporter 配置: `/root/.openclaw/workspace/config/mcporter.json`
- 启动脚本: `/root/.openclaw/workspace/scripts/start-xiaohongshu-mcp.sh`

## 启动方法

### 方法 1: 使用启动脚本
```bash
/root/.openclaw/workspace/scripts/start-xiaohongshu-mcp.sh
```

### 方法 2: 直接运行
```bash
# 默认模式
xiaohongshu-mcp

# 无头模式（适用于服务器环境）
xiaohongshu-mcp --headless

# 视觉模式（使用截图）
xiaohongshu-mcp --vision
```

### 方法 3: 使用 npx
```bash
npx xiaohongshu-mcp@latest
```

## 使用方法

### 通过 mcporter 调用

```bash
# 列出可用工具
mcporter tools xiaohongshu

# 调用工具
mcporter call xiaohongshu <tool_name> '{"param": "value"}'
```

### 可用工具

| 工具名 | 描述 |
|--------|------|
| `browser_navigate` | 导航到指定 URL |
| `browser_is_login` | 检查用户是否已登录 |
| `browser_get_xiaohongshu_cookie` | 获取小红书的 cookie |
| `browser_get_qr_code` | 获取二维码，用户需要扫描二维码登录 |
| `browser_click` | 在网页上执行点击 |
| `browser_type` | 在可编辑元素中输入文本 |
| `browser_press_key` | 按下键盘按键 |

### MCP 配置示例

在 `~/.openclaw/config/mcp.json` 中添加:

```json
{
  "mcpServers": {
    "xiaohongshu": {
      "command": "npx",
      "args": [
        "xiaohongshu-mcp@latest"
      ]
    }
  }
}
```

### 无头模式配置（服务器环境）

```json
{
  "mcpServers": {
    "xiaohongshu": {
      "command": "npx",
      "args": [
        "xiaohongshu-mcp@latest",
        "--headless"
      ]
    }
  }
}
```

## 首次登录

1. 启动服务后，调用 `browser_get_qr_code` 工具获取二维码
2. 使用小红书 App 扫描二维码登录
3. 登录成功后，cookie 会被保存，后续操作无需再次登录

## 参考文档

- GitHub: https://github.com/xpzouying/xiaohongshu-mcp
- MCP 文档: https://modelcontextprotocol.io
