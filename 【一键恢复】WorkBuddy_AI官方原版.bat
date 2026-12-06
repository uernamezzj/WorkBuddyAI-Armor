@echo off
chcp 936 >nul
title WorkBuddy AI 一键恢复官方原版
cd /d "%~dp0"

echo ================================================================
echo    WorkBuddy AI 一键恢复官方原版 (停止网关 + 全层无损还原)
echo ================================================================
echo.

taskkill /F /IM "WorkBuddyAI.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddyAI-app.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddy AI.exe" /T >nul 2>&1

python "%~dp0wbai_armor_ctl.py" --restore %*
echo.
pause
