# OneBot API Test Script
param(
    [Parameter(Mandatory=$true)]
    [string]$Action,
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$Args
)
$ApiHost = "127.0.0.1"
$ApiPort = 3000
$BaseUrl = "http://$ApiHost`:$ApiPort"
function Invoke-OneBotApi($endpoint, $method = "GET", $body = $null) {
    $url = "$BaseUrl/$endpoint"
    if ($method -eq "GET") {
        $response = Invoke-RestMethod -Uri $url -Method GET -TimeoutSec 10
    } else {
        $jsonBody = $body | ConvertTo-Json -Depth 10 -Compress
        $response = Invoke-RestMethod -Uri $url -Method POST -ContentType "application/json" -Body $jsonBody -TimeoutSec 10
    }
    if ($response.retcode -eq 0) { return $response.data }
    else { throw "API Error: $($response.status)" }
}
switch ($Action) {
    "get-login-info" {
        $data = Invoke-OneBotApi "get_login_info"
        Write-Host "QQ: $($data.user_id)"
        Write-Host "Nickname: $($data.nickname)"
    }
    "get-version" {
        $data = Invoke-OneBotApi "get_version_info"
        Write-Host "App: $($data.app_name) $($data.app_version)"
    }
    "send-private" {
        $body = @{ user_id = [long]$Args[0]; message = $Args[1] }
        $data = Invoke-OneBotApi "send_private_msg" "POST" $body
        Write-Host "Sent! ID: $($data.message_id)"
    }
    default { Write-Host "Unknown action: $Action" }
}