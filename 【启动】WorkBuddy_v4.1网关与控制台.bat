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
powershell -NoProfile -Command "try { Invoke-RestMethod http://127.0.0.1:18841/health -TimeoutSec 1 | Out-Null } catch { Start-Process -FilePath 'node' -ArgumentList 'v41_gateway.mjs' -WorkingDirectory '%~dp0' -WindowStyle Hidden }"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:18841/__ui"
echo [OK] WorkBuddy Armor v4.1 网关已启动: http://127.0.0.1:18841/__ui
pause
