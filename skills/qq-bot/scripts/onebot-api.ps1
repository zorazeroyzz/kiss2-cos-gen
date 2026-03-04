# OneBot API 调用脚本
# 用于与 Lagrange OneBot HTTP API 交互

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        "send-private", "send-group", "send",
        "get-friends", "get-groups", "get-group-members",
        "get-login-info", "get-status", "get-version",
        "delete-friend", "set-group-kick", "set-group-ban",
        "set-group-admin", "set-group-card", "set-group-name",
        "send-group-notice", "get-group-info"
    )]
    [string]$Action,
    
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Args,
    
    [string]$Host = $null,
    [int]$Port = 0
)

$ErrorActionPreference = "Stop"

# 从 OpenClaw 配置读取
function Get-Config($key, $default) {
    try {
        $value = & openclaw config get "qqbot.$key" 2>$null
        if ($value) { return $value }
    } catch {}
    return $default
}

# 获取 API 基础地址
$ApiHost = if ($Host) { $Host } else { Get-Config "http_host" "127.0.0.1" }
$ApiPort = if ($Port) { $Port } else { [int](Get-Config "http_port" "3000") }
$BaseUrl = "http://$ApiHost`:$ApiPort"

# 调用 API 函数
function Invoke-OneBotApi($endpoint, $method = "GET", $body = $null) {
    $url = "$BaseUrl/$endpoint"
    
    try {
        if ($method -eq "GET") {
            $response = Invoke-RestMethod -Uri $url -Method GET -TimeoutSec 10
        } else {
            $jsonBody = $body | ConvertTo-Json -Depth 10 -Compress
            $response = Invoke-RestMethod -Uri $url -Method POST `
                -ContentType "application/json" `
                -Body $jsonBody `
                -TimeoutSec 10
        }
        
        if ($response.retcode -eq 0) {
            return $response.data
        } else {
            throw "API 错误: $($response.status) (code: $($response.retcode))"
        }
    } catch {
        if ($_.Exception.Response) {
            throw "HTTP 错误: $($_.Exception.Response.StatusCode)"
        }
        throw $_
    }
}

# 解析参数
function Parse-Args($expected, $optional = @()) {
    $result = @{}
    for ($i = 0; $i -lt $expected.Count; $i++) {
        if ($i -ge $Args.Count) {
            throw "缺少参数: $($expected[$i])"
        }
        $result[$expected[$i]] = $Args[$i]
    }
    for ($i = 0; $i -lt $optional.Count; $i++) {
        $idx = $expected.Count + $i
        if ($idx -lt $Args.Count) {
            $result[$optional[$i]] = $Args[$idx]
        }
    }
    return $result
}

# 主逻辑
switch ($Action) {
    # 获取登录信息
    "get-login-info" {
        $data = Invoke-OneBotApi "get_login_info"
        [PSCustomObject]@{
            QQ = $data.user_id
            昵称 = $data.nickname
        } | Format-List
    }
    
    # 获取版本信息
    "get-version" {
        $data = Invoke-OneBotApi "get_version_info"
        [PSCustomObject]@{
            应用名称 = $data.app_name
            应用版本 = $data.app_version
            协议版本 = $data.protocol_version
        } | Format-List
    }
    
    # 获取状态
    "get-status" {
        $data = Invoke-OneBotApi "get_status"
        [PSCustomObject]@{
            在线 = $data.online
            正常 = $data.good
            统计 = $data.stat | ConvertTo-Json -Depth 3
        } | Format-List
    }
    
    # 发送私聊消息
    "send-private" {
        $p = Parse-Args @("user_id", "message")
        $body = @{
            user_id = [long]$p.user_id
            message = $p.message
        }
        $data = Invoke-OneBotApi "send_private_msg" "POST" $body
        Write-Host "消息已发送 (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 发送群消息
    "send-group" {
        $p = Parse-Args @("group_id", "message")
        $body = @{
            group_id = [long]$p.group_id
            message = $p.message
        }
        $data = Invoke-OneBotApi "send_group_msg" "POST" $body
        Write-Host "消息已发送 (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 通用发送（自动判断私聊/群聊）
    "send" {
        if ($Args.Count -lt 3) {
            throw "用法: send <private|group> <id> <message>"
        }
        $type = $Args[0]
        $id = $Args[1]
        $message = $Args[2..($Args.Count-1)] -join " "
        
        if ($type -eq "private") {
            $body = @{ user_id = [long]$id; message = $message }
            $data = Invoke-OneBotApi "send_private_msg" "POST" $body
        } elseif ($type -eq "group") {
            $body = @{ group_id = [long]$id; message = $message }
            $data = Invoke-OneBotApi "send_group_msg" "POST" $body
        } else {
            throw "未知类型: $type (应为 private 或 group)"
        }
        Write-Host "消息已发送 (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 获取好友列表
    "get-friends" {
        $data = Invoke-OneBotApi "get_friend_list"
        $data | ForEach-Object {
            [PSCustomObject]@{
                QQ = $_.user_id
                昵称 = $_.nickname
                备注 = $_.remark
            }
        } | Format-Table -AutoSize
        Write-Host "共 $($data.Count) 位好友" -ForegroundColor Gray
    }
    
    # 获取群列表
    "get-groups" {
        $data = Invoke-OneBotApi "get_group_list"
        $data | ForEach-Object {
            [PSCustomObject]@{
                群号 = $_.group_id
                群名 = $_.group_name
                成员数 = $_.member_count
                上限 = $_.max_member_count
            }
        } | Format-Table -AutoSize
        Write-Host "共 $($data.Count) 个群" -ForegroundColor Gray
    }
    
    # 获取群成员
    "get-group-members" {
        $p = Parse-Args @("group_id")
        $body = @{ group_id = [long]$p.group_id }
        $data = Invoke-OneBotApi "get_group_member_list" "POST" $body
        $data | ForEach-Object {
            [PSCustomObject]@{
                QQ = $_.user_id
                昵称 = $_.nickname
                群名片 = $_.card
                权限 = switch ($_.role) {
                    "owner" { "群主" }
                    "admin" { "管理员" }
                    default { "成员" }
                }
                入群时间 = if ($_.join_time) { 
                    [DateTimeOffset]::FromUnixTimeSeconds($_.join_time).LocalDateTime 
                } else { "-" }
            }
        } | Format-Table -AutoSize
        Write-Host "共 $($data.Count) 位成员" -ForegroundColor Gray
    }
    
    # 获取群信息
    "get-group-info" {
        $p = Parse-Args @("group_id")
        $body = @{ group_id = [long]$p.group_id }
        $data = Invoke-OneBotApi "get_group_info" "POST" $body
        [PSCustomObject]@{
            群号 = $data.group_id
            群名 = $data.group_name
            成员数 = $data.member_count
            上限 = $data.max_member_count
        } | Format-List
    }
    
    # 删除好友
    "delete-friend" {
        $p = Parse-Args @("user_id")
        $body = @{ user_id = [long]$p.user_id }
        Invoke-OneBotApi "delete_friend" "POST" $body | Out-Null
        Write-Host "好友已删除" -ForegroundColor Green
    }
    
    # 踢出群成员
    "set-group-kick" {
        $p = Parse-Args @("group_id", "user_id") @("reject_add_request")
        $body = @{
            group_id = [long]$p.group_id
            user_id = [long]$p.user_id
            reject_add_request = if ($p.reject_add_request -eq "true") { $true } else { $false }
        }
        Invoke-OneBotApi "set_group_kick" "POST" $body | Out-Null
        Write-Host "成员已踢出" -ForegroundColor Green
    }
    
    # 设置群禁言
    "set-group-ban" {
        $p = Parse-Args @("group_id", "user_id", "duration")
        $body = @{
            group_id = [long]$p.group_id
            user_id = [long]$p.user_id
            duration = [int]$p.duration * 60  # 转换为秒
        }
        Invoke-OneBotApi "set_group_ban" "POST" $body | Out-Null
        if ($p.duration -eq "0") {
            Write-Host "禁言已解除" -ForegroundColor Green
        } else {
            Write-Host "已禁言 $($p.duration) 分钟" -ForegroundColor Green
        }
    }
    
    # 设置群管理员
    "set-group-admin" {
        $p = Parse-Args @("group_id", "user_id") @("enable")
        $body = @{
            group_id = [long]$p.group_id
            user_id = [long]$p.user_id
            enable = if ($p.enable -eq "false") { $false } else { $true }
        }
        Invoke-OneBotApi "set_group_admin" "POST" $body | Out-Null
        $action = if ($body.enable) { "设置" } else { "取消" }
        Write-Host "${action}管理员成功" -ForegroundColor Green
    }
    
    # 设置群名片
    "set-group-card" {
        $p = Parse-Args @("group_id", "user_id", "card")
        $body = @{
            group_id = [long]$p.group_id
            user_id = [long]$p.user_id
            card = $p.card
        }
        Invoke-OneBotApi "set_group_card" "POST" $body | Out-Null
        Write-Host "群名片已设置" -ForegroundColor Green
    }
    
    # 设置群名
    "set-group-name" {
        $p = Parse-Args @("group_id", "group_name")
        $body = @{
            group_id = [long]$p.group_id
            group_name = $p.group_name
        }
        Invoke-OneBotApi "set_group_name" "POST" $body | Out-Null
        Write-Host "群名已修改" -ForegroundColor Green
    }
    
    # 发送群公告
    "send-group-notice" {
        $p = Parse-Args @("group_id", "content")
        $body = @{
            group_id = [long]$p.group_id
            content = $p.content
        }
        # 使用 _send_group_notice 或 send_group_notice（Lagrange 扩展）
        try {
            Invoke-OneBotApi "_send_group_notice" "POST" $body | Out-Null
            Write-Host "群公告已发布" -ForegroundColor Green
        } catch {
            Write-Host "发送失败: $_" -ForegroundColor Red
            Write-Host "注意: 部分协议端可能不支持此 API" -ForegroundColor Yellow
        }
    }
}
