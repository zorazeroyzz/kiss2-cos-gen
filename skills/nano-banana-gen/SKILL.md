---
name: nano-banana-gen
description: NB2图片生成/编辑/合成/多轮迭代。基于OpenAI兼容API中转站调用Gemini图像模型。支持文生图、图片编辑、多图合成（最多14张）、多轮对话迭代优化。
---

# Nano Banana Gen

基于中转站API的NB2图片生成工具集。

## 环境变量

- `NB_API_URL` — API地址（默认 https://ai.ajiai.top/v1/chat/completions）
- `NB_API_KEY` — API密钥
- `NB_MODEL` — 模型名（默认 AJbanana3-4k）

## 脚本

| 脚本 | 用途 |
|------|------|
| generate_image.py | 文生图 |
| edit_image.py | 编辑/修改图片 |
| compose_images.py | 多图合成（最多14张） |
| chat_image.py | 多轮对话迭代优化 |

## 用法

```bash
# 文生图
python scripts/generate_image.py "一个穿女仆装的coser" output.jpg --aspect 2:3 --size 4K

# 编辑图片
python scripts/edit_image.py input.jpg "把背景换成教堂" output.jpg

# 多图合成
python scripts/compose_images.py "图1的人摆图2的姿势" output.jpg img1.jpg img2.jpg

# 多轮迭代
python scripts/chat_image.py
```
