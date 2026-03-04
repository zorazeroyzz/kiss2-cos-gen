#!/bin/bash
# 小红书热点自动跟进 - 启动脚本

echo "🚀 启动热点自动跟进系统..."

# 设置环境变量
export NB_API_URL="https://ai.ajiai.top/v1/chat/completions"
export NB_API_KEY="sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj"
export NB_MODEL="AJbanana3-4k"

# 运行
python auto_hot_tracker.py "$@"
