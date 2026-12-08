@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 一键还原官方
cd /d "%~dp0"
call "%~dp0_ensure_python.bat"
if errorlevel 1 (
    pause
    exit /b 1
)
echo [WorkBuddy Armor v4.1] 正在还原静态模板、Layer 2 补丁与网关路由...
"%WB_PYTHON%" v41_ctl.py restore --edition both --scope all --kill-running
"%WB_PYTHON%" v41_ctl.py inspect
pause
