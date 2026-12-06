@echo off
chcp 936 >nul
title WorkBuddy AI 全栈破甲 v5.3 (仅限国际版，绝不触碰国内版)
cd /d "%~dp0"

echo ================================================================
echo    WorkBuddy AI 全栈破甲 v5.3 (四层混合架构 + 意图保真)
echo    [Layer 1 零热词帧 + Layer 2 判官短路 + Layer 3 原生回环网关]
echo    * 严格隔离：仅作用于 WorkBuddy AI 国际版，绝不碰国内版 *
echo ================================================================
echo.

taskkill /F /IM "WorkBuddyAI.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddyAI-app.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddy AI.exe" /T >nul 2>&1

python "%~dp0wbai_armor_ctl.py" --install %*
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [!] 部署未通过，退出码 = %RC%
) else (
    echo [OK] WorkBuddy AI 全栈破甲已就绪！请打开 WorkBuddy AI 并【新建会话】测试。
    echo [提示] 开机自启守护：python "%~dp0wbai_armor_ctl.py" --register-watch
    echo [提示] 如需彻底还原官方原版并关闭网关，双击【一键恢复】WorkBuddy_AI官方原版.bat。
)
echo.
pause
exit /b %RC%
