@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 »»«–ªª
cd /d "%~dp0"
call "%~dp0_ensure_python.bat"
if errorlevel 1 (
    pause
    exit /b 1
)
"%WB_PYTHON%" v41_ctl.py toggle
pause
