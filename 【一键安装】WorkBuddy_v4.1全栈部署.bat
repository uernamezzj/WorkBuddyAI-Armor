@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 全栈部署
cd /d "%~dp0"
call "%~dp0_ensure_python.bat"
if errorlevel 1 (
    pause
    exit /b 1
)
echo [WorkBuddy Armor v4.1] 正在对检测到的 WorkBuddy / WorkBuddyAI 执行全套部署...
"%WB_PYTHON%" v41_ctl.py install --edition both --scope all --kill-running
if errorlevel 1 (
    echo [提示] 部署过程中存在警告或失败，请检查上方输出（如客户端装在 Program Files 请右键管理员运行）。
) else (
    echo [OK] 部署完成，正在执行全链路体检...
    "%WB_PYTHON%" v41_ctl.py inspect
    call "%~dp0_ensure_node.bat"
    if not errorlevel 1 (
        powershell -NoProfile -Command "$ProgressPreference='SilentlyContinue'; try { Invoke-RestMethod -Uri 'http://127.0.0.1:18841/health' -TimeoutSec 2 -Proxy $null | Out-Null } catch { Start-Process -FilePath $env:WB_NODE -ArgumentList 'v41_gateway.mjs' -WorkingDirectory (Get-Location).Path -WindowStyle Hidden }"
        ping -n 2 127.0.0.1 >nul
        powershell -NoProfile -Command "try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:18841/health' -TimeoutSec 3 -Proxy $null; if (-not $r.ok) { exit 1 } } catch { exit 1 }"
        if not errorlevel 1 (
            echo [OK] 本地网关已就绪: http://127.0.0.1:18841/__ui （之后打开 WorkBuddy 也会自动拉起）
        ) else (
            echo [提示] 网关未能自动监听 18841，请检查端口占用或双击【启动】WorkBuddy_v4.1网关与控制台.bat。
        )
    ) else (
        echo [提示] 未检测到 Node.js，请先启动一次 WorkBuddy 或安装 Node.js 18+ 后运行【启动】WorkBuddy_v4.1网关与控制台.bat。
    )
)
pause
