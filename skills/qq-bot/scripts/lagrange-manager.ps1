# Lagrange 管理脚本
# 用于启动、停止、检查 Lagrange QQ 协议端状态

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("start", "stop", "status", "restart", "install")]
    [string]$Action,
    
    [switch]$Daemon,
    [string]$ConfigPath,
    [string]$DataDir = "$env:USERPROFILE\.lagrange"
)

$ErrorActionPreference = "Stop"

# 配置
$LagrangeVersion = "0.3.0"  # 最新稳定版
$LagrangeRepo = "LagrangeDev/Lagrange.Core"
$LagrangeDir = "$DataDir\lagrange-core"
$ConfigFile = if ($ConfigPath) { $ConfigPath } else { "$DataDir\lagrange.json" }
$PidFile = "$DataDir\lagrange.pid"

# 检测架构
function Get-Architecture {
    $arch = [System.Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture
    switch ($arch) {
        "X64" { return "x64" }
        "Arm64" { return "arm64" }
        default { throw "不支持的架构: $arch" }
    }
}

# 检查 .NET
function Test-DotNet {
    try {
        $version = dotnet --version
        $major = [int]($version -split '\.')[0]
        if ($major -ge 8) {
            return $true
        }
        Write-Host ".NET 版本过低: $version, 需要 8.0+" -ForegroundColor Yellow
        return $false
    } catch {
        Write-Host ".NET 未安装" -ForegroundColor Yellow
        return $false
    }
}

# 下载 Lagrange
function Install-Lagrange {
    Write-Host "正在下载 Lagrange..." -ForegroundColor Cyan
    
    $arch = Get-Architecture
    $platform = "win-$arch"
    
    # 创建目录
    New-Item -ItemType Directory -Force -Path $LagrangeDir | Out-Null
    
    # 获取最新 release
    $releaseUrl = "https://api.github.com/repos/$LagrangeRepo/releases/latest"
    try {
        $release = Invoke-RestMethod -Uri $releaseUrl -TimeoutSec 30
        $asset = $release.assets | Where-Object { $_.name -like "*Lagrange.OneBot*$platform*.zip" } | Select-Object -First 1
        
        if (-not $asset) {
            throw "未找到适用于 $platform 的 Lagrange 版本"
        }
        
        $downloadUrl = $asset.browser_download_url
        $zipPath = "$DataDir\lagrange.zip"
        
        Write-Host "下载: $($asset.name)" -ForegroundColor Gray
        Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
        
        # 解压
        Expand-Archive -Path $zipPath -DestinationPath $LagrangeDir -Force
        Remove-Item $zipPath -Force
        
        Write-Host "Lagrange 安装完成: $LagrangeDir" -ForegroundColor Green
    } catch {
        throw "下载失败: $_"
    }
}

# 确保配置文件存在
function Ensure-Config {
    if (-not (Test-Path $ConfigFile)) {
        Write-Host "创建默认配置文件..." -ForegroundColor Yellow
        
        # 从 OpenClaw 配置读取
        $uin = openclaw config get qqbot.uin 2>$null
        $signServer = openclaw config get qqbot.sign_server 2>$null
        $httpHost = openclaw config get qqbot.http_host 2>$null
        $httpPort = openclaw config get qqbot.http_port 2>$null
        $wsPort = openclaw config get qqbot.ws_port 2>$null
        
        if (-not $httpHost) { $httpHost = "127.0.0.1" }
        if (-not $httpPort) { $httpPort = 3000 }
        if (-not $wsPort) { $wsPort = 3001 }
        
        $config = @{
            Logging = @{
                LogLevel = @{
                    Default = "Information"
                    "Microsoft" = "Warning"
                }
            }
            Account = @{
                Uin = if ($uin) { [long]$uin } else { 0 }
                Password = ""
                Protocol = "Linux"
                AutoReconnect = $true
                GetOptimumServer = $true
            }
            Message = @{
                IgnoreSelf = $true
                StringPost = $false
            }
            Servers = @(
                @{
                    Type = "HttpPost"
                    Host = $httpHost
                    Port = $httpPort
                    Suffix = "/"
                    HeartbeatInterval = 5000
                    HeartbeatEnable = $true
                    AccessToken = ""
                }
                @{
                    Type = "Http"
                    Host = $httpHost
                    Port = $httpPort
                    AccessToken = ""
                }
                @{
                    Type = "WebSocket"
                    Host = $httpHost
                    Port = $wsPort
                    AccessToken = ""
                }
            )
        }
        
        if ($signServer) {
            $config.Account.SignServerUrl = $signServer
        }
        
        $config | ConvertTo-Json -Depth 10 | Out-File -FilePath $ConfigFile -Encoding UTF8
        Write-Host "配置文件已创建: $ConfigFile" -ForegroundColor Green
        Write-Host "请编辑配置文件设置 QQ 号，或运行: openclaw config set qqbot.uin YOUR_QQ_NUMBER" -ForegroundColor Yellow
    }
}

# 启动 Lagrange
function Start-Lagrange {
    if (Get-Process -Name "Lagrange.OneBot" -ErrorAction SilentlyContinue) {
        Write-Host "Lagrange 已经在运行中" -ForegroundColor Yellow
        return
    }
    
    if (-not (Test-DotNet)) {
        Write-Host "请安装 .NET 8.0+：https://dotnet.microsoft.com/download" -ForegroundColor Red
        exit 1
    }
    
    if (-not (Test-Path "$LagrangeDir\Lagrange.OneBot.dll")) {
        Install-Lagrange
    }
    
    Ensure-Config
    
    Write-Host "启动 Lagrange..." -ForegroundColor Cyan
    
    $exePath = "$LagrangeDir\Lagrange.OneBot.exe"
    if (-not (Test-Path $exePath)) {
        # 尝试用 dotnet 运行
        $dllPath = "$LagrangeDir\Lagrange.OneBot.dll"
        if ($Daemon) {
            Start-Process -FilePath "dotnet" -ArgumentList $dllPath, "-c", $ConfigFile -WindowStyle Hidden
        } else {
            Start-Process -FilePath "dotnet" -ArgumentList $dllPath, "-c", $ConfigFile -NoNewWindow -Wait
        }
    } else {
        if ($Daemon) {
            Start-Process -FilePath $exePath -ArgumentList "-c", $ConfigFile -WindowStyle Hidden
        } else {
            Start-Process -FilePath $exePath -ArgumentList "-c", $ConfigFile -NoNewWindow -Wait
        }
    }
    
    Start-Sleep -Seconds 2
    
    $process = Get-Process -Name "Lagrange.OneBot" -ErrorAction SilentlyContinue
    if ($process) {
        $process.Id | Out-File $PidFile
        Write-Host "Lagrange 已启动 (PID: $($process.Id))" -ForegroundColor Green
        Write-Host "HTTP API: http://$((Get-ConfigValue "http_host" "127.0.0.1")):$((Get-ConfigValue "http_port" "3000"))" -ForegroundColor Gray
        Write-Host "WebSocket: ws://$((Get-ConfigValue "http_host" "127.0.0.1")):$((Get-ConfigValue "ws_port" "3001"))/" -ForegroundColor Gray
        if (-not $Daemon) {
            Write-Host "`n按 Ctrl+C 停止..." -ForegroundColor Yellow
        }
    } else {
        Write-Host "启动失败，请检查日志" -ForegroundColor Red
    }
}

# 辅助函数：获取配置值
function Get-ConfigValue($key, $default) {
    $value = openclaw config get "qqbot.$key" 2>$null
    if ($value) { return $value }
    return $default
}

# 停止 Lagrange
function Stop-Lagrange {
    $process = Get-Process -Name "Lagrange.OneBot" -ErrorAction SilentlyContinue
    if ($process) {
        $process | Stop-Process -Force
        Write-Host "Lagrange 已停止" -ForegroundColor Green
    } else {
        Write-Host "Lagrange 未在运行" -ForegroundColor Yellow
    }
    
    if (Test-Path $PidFile) {
        Remove-Item $PidFile -Force
    }
}

# 查看状态
function Get-Status {
    $process = Get-Process -Name "Lagrange.OneBot" -ErrorAction SilentlyContinue
    if ($process) {
        Write-Host "状态: 运行中" -ForegroundColor Green
        Write-Host "PID: $($process.Id)" -ForegroundColor Gray
        Write-Host "启动时间: $($process.StartTime)" -ForegroundColor Gray
        Write-Host "内存使用: $([math]::Round($process.WorkingSet64 / 1MB, 2)) MB" -ForegroundColor Gray
        
        # 测试 HTTP 接口
        $httpHost = Get-ConfigValue "http_host" "127.0.0.1"
        $httpPort = Get-ConfigValue "http_port" "3000"
        try {
            $response = Invoke-RestMethod -Uri "http://$httpHost`:$httpPort/get_version_info" -TimeoutSec 3
            Write-Host "OneBot API: 正常" -ForegroundColor Green
            Write-Host "协议版本: $($response.data.protocol_version)" -ForegroundColor Gray
        } catch {
            Write-Host "OneBot API: 未响应" -ForegroundColor Yellow
        }
    } else {
        Write-Host "状态: 未运行" -ForegroundColor Red
    }
}

# 主逻辑
switch ($Action) {
    "start" { Start-Lagrange }
    "stop" { Stop-Lagrange }
    "restart" { Stop-Lagrange; Start-Sleep -Seconds 2; Start-Lagrange }
    "status" { Get-Status }
    "install" { Install-Lagrange }
}
