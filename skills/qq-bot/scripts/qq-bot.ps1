#!/usr/bin/env pwsh
# QQ Bot CLI 入口脚本
# 用法: qq-bot <command> [args...]

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Split-Path -Parent $ScriptDir

function Show-Help {
    Write-Host @"
QQ Bot CLI - Lagrange OneBot 管理工具

用法: qq-bot <command> [args...]

启动管理:
  start [--daemon]          启动 Lagrange（--daemon 后台运行）
  stop                      停止 Lagrange
  restart                   重启 Lagrange
  status                    查看运行状态

消息发送:
  send private <qq> <msg>   发送私聊消息
  send group <群号> <msg>   发送群消息

信息查询:
  get-friends               获取好友列表
  get-groups                获取群列表
  get-group-members <群号>  获取群成员
  get-login-info            获取登录信息

群管功能:
  group-kick <群号> <qq> [原因]      踢出群成员
  group-ban <群号> <qq> <分钟>      禁言（0 解除）
  group-set-admin <群号> <qq>       设置管理员
  group-send-notice <群号> <内容>   发送群公告

配置:
  设置 QQ 号: openclaw config set qqbot.uin YOUR_QQ
  查看配置:   openclaw config list | findstr qqbot

更多帮助: https://github.com/LagrangeDev/Lagrange.Core
"@ -ForegroundColor Cyan
}

$command = $args[0]
$remainingArgs = $args[1..($args.Length-1)]

switch ($command) {
    # 启动管理
    "start" { 
        & "$ScriptDir\lagrange-manager.ps1" -Action start @remainingArgs
    }
    "stop" { 
        & "$ScriptDir\lagrange-manager.ps1" -Action stop
    }
    "restart" { 
        & "$ScriptDir\lagrange-manager.ps1" -Action restart
    }
    "status" { 
        & "$ScriptDir\lagrange-manager.ps1" -Action status
    }
    "install" {
        & "$ScriptDir\lagrange-manager.ps1" -Action install
    }
    
    # 消息发送
    "send" {
        & "$ScriptDir\onebot-api.ps1" -Action send @remainingArgs
    }
    "send-private" {
        & "$ScriptDir\onebot-api.ps1" -Action send-private @remainingArgs
    }
    "send-group" {
        & "$ScriptDir\onebot-api.ps1" -Action send-group @remainingArgs
    }
    
    # 信息查询
    "get-friends" {
        & "$ScriptDir\onebot-api.ps1" -Action get-friends
    }
    "get-groups" {
        & "$ScriptDir\onebot-api.ps1" -Action get-groups
    }
    "get-group-members" {
        & "$ScriptDir\onebot-api.ps1" -Action get-group-members @remainingArgs
    }
    "get-login-info" {
        & "$ScriptDir\onebot-api.ps1" -Action get-login-info
    }
    
    # 群管功能
    "group-kick" {
        & "$ScriptDir\onebot-api.ps1" -Action set-group-kick @remainingArgs
    }
    "group-ban" {
        & "$ScriptDir\onebot-api.ps1" -Action set-group-ban @remainingArgs
    }
    "group-set-admin" {
        & "$ScriptDir\onebot-api.ps1" -Action set-group-admin @remainingArgs
    }
    "group-send-notice" {
        & "$ScriptDir\onebot-api.ps1" -Action send-group-notice @remainingArgs
    }
    
    # 帮助
    "help" { Show-Help }
    default { Show-Help }
}
