# Nano Banana API 直接调用生图

直接调用 nn.147ai.com API 生成图片，支持参考图。

## 使用方法

```bash
# 文生图
nbgen "提示词"

# 图生图（带参考图）
nbgen "提示词" /path/to/ref.jpg

# 指定输出路径
nbgen "提示词" /path/to/ref.jpg /path/to/output.png
```

## 配置

在 `config.json` 中配置 API key：
```json
{
  "api_key": "your-api-key",
  "base_url": "https://nn.147ai.com/v1"
}
```
