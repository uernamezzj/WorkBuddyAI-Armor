@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 网关与控制台
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
    echo [错误] 未检测到 Node.js，请先安装 Node.js 18+ 后重试。
    pause
    exit /b 1
)
echo [WorkBuddy Armor v4.1] 正在后台检查端口 18841 并打开控制台...
powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; try { Invoke-RestMethod -Uri 'http://127.0.0.1:18841/health' -TimeoutSec 2 -Proxy $null | Out-Null } catch { Start-Process -FilePath 'node' -ArgumentList 'v41_gateway.mjs' -WorkingDirectory (Get-Location).Path -WindowStyle Hidden }"
timeout /t 2 /nobreak >nul
powershell -NoProfile -Command "try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:18841/health' -TimeoutSec 3 -Proxy $null; if (-not $r.ok) { exit 1 } } catch { exit 1 }"
if errorlevel 1 (
    echo [错误] 网关未能成功监听 http://127.0.0.1:18841 ，请检查端口占用或直接运行 node v41_gateway.mjs 查看报错。
    pause
    exit /b 1
)
start "" "http://127.0.0.1:18841/__ui"
echo [OK] WorkBuddy Armor v4.1 网关已启动: http://127.0.0.1:18841/__ui
pause
