# Cloudflare Email Worker 配置指南

## 方案概述
使用 Cloudflare Email Workers 接收邮件，通过 HTTP 回调发送到本地服务器，无需 25 端口。

## 配置步骤

### 1. 登录 Cloudflare Dashboard
- 访问 https://dash.cloudflare.com
- 选择域名：zorazeroyzz.top

### 2. 启用 Email Routing
1. 进入「Email」→「Email Routing」
2. 点击「Get Started」
3. 启用 Email Routing 功能

### 3. 创建 Email Worker
1. 进入「Workers & Pages」
2. 点击「Create Application」→「Create Worker」
3. 名称：`freemail-worker`

### 4. 编写 Worker 脚本

```javascript
export default {
  async email(message, env, ctx) {
    // 提取邮件信息
    const emailData = {
      from: message.from,
      to: message.to,
      subject: message.headers.get('subject') || '',
      text: await message.text(),
      html: await message.html(),
      headers: Object.fromEntries(message.headers.entries()),
      timestamp: new Date().toISOString()
    };

    // 发送到你的服务器
    const response = await fetch('http://122.51.0.151:8080/api/webhook/email', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer 8a61b77dd13f2b57531978a536c9db4dcf4d23beccec3a47d2691e1dfa7d3440'
      },
      body: JSON.stringify(emailData)
    });

    if (!response.ok) {
      console.error('Failed to forward email:', await response.text());
      // 可以选择重试或丢弃
    }
  }
};
```

### 5. 配置 Email Routing 规则
1. 进入「Email」→「Routing Rules」
2. 添加 Catch-all 规则：
   - 匹配：`*@zorazeroyzz.top`
   - 动作：Send to a Worker
   - Worker：`freemail-worker`

### 6. 验证配置
发送测试邮件到任意 `@zorazeroyzz.top` 地址，检查服务器是否收到。

## 服务器端配置

需要修改 freemail-server 添加 webhook 接收端点。

见 `server_webhook_patch.py`
