@echo off
REM 小红书热点自动跟进 - Windows启动脚本

echo 🚀 启动热点自动跟进系统...

REM 设置环境变量
set NB_API_URL=https://ai.ajiai.top/v1/chat/completions
set NB_API_KEY=sk-bwisGwPWmVIrnf6dg7FZzgR9NWYC3Kt2t9tvi3Mjk8h1JOpj
set NB_MODEL=AJbanana3-4k

REM 运行
python auto_hot_tracker.py %*
