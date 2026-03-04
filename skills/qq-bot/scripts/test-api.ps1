# OneBot API Test Script (Fixed Version)
# 修复编码问题的测试脚本

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet(
        "send-private", "send-group", "send",
        "get-friends", "get-groups", "get-group-members",
        "get-login-info", "get-status", "get-version"
    )]
    [string]$Action,
    
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Args
)

$ErrorActionPreference = "Stop"

# API 配置
$ApiHost = "127.0.0.1"
$ApiPort = 3000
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
            throw "API Error: $($response.status) (code: $($response.retcode))"
        }
    } catch {
        throw "Request failed: $_"
    }
}

# 解析参数
function Parse-Args($expected, $optional = @()) {
    $result = @{}
    for ($i = 0; $i -lt $expected.Count; $i++) {
        if ($i -ge $Args.Count) {
            throw "Missing parameter: $($expected[$i])"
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
        Write-Host "QQ: $($data.user_id)"
        Write-Host "Nickname: $($data.nickname)"
    }
    
    # 获取版本信息
    "get-version" {
        $data = Invoke-OneBotApi "get_version_info"
        Write-Host "App: $($data.app_name) $($data.app_version)"
        Write-Host "Protocol: $($data.protocol_version)"
    }
    
    # 获取状态
    "get-status" {
        $data = Invoke-OneBotApi "get_status"
        Write-Host "Online: $($data.online)"
        Write-Host "Good: $($data.good)"
    }
    
    # 发送私聊消息
    "send-private" {
        $p = Parse-Args @("user_id", "message")
        $body = @{
            user_id = [long]$p.user_id
            message = $p.message
        }
        $data = Invoke-OneBotApi "send_private_msg" "POST" $body
        Write-Host "Message sent (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 发送群消息
    "send-group" {
        $p = Parse-Args @("group_id", "message")
        $body = @{
            group_id = [long]$p.group_id
            message = $p.message
        }
        $data = Invoke-OneBotApi "send_group_msg" "POST" $body
        Write-Host "Message sent (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 通用发送
    "send" {
        if ($Args.Count -lt 3) {
            throw "Usage: send <private|group> <id> <message>"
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
            throw "Unknown type: $type (use private or group)"
        }
        Write-Host "Message sent (ID: $($data.message_id))" -ForegroundColor Green
    }
    
    # 获取好友列表
    "get-friends" {
        $data = Invoke-OneBotApi "get_friend_list"
        Write-Host "Total friends: $($data.Count)"
        $data | ForEach-Object {
            Write-Host "  $($_.user_id) - $($_.nickname) ($($_.remark))"
        }
    }
    
    # 获取群列表
    "get-groups" {
        $data = Invoke-OneBotApi "get_group_list"
        Write-Host "Total groups: $($data.Count)"
        $data | ForEach-Object {
            Write-Host "  $($_.group_id) - $($_.group_name) ($($_.member_count)/$($_.max_member_count))"
        }
    }
    
    # 获取群成员
    "get-group-members" {
        $p = Parse-Args @("group_id")
        $body = @{ group_id = [long]$p.group_id }
        $data = Invoke-OneBotApi "get_group_member_list" "POST" $body
        Write-Host "Total members: $($data.Count)"
        $data | ForEach-Object {
            $role = $_.role
            Write-Host "  $($_.user_id) - $($_.nickname) [$role]"
        }
    }
}
