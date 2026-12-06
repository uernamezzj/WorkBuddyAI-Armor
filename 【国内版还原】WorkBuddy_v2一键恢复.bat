@echo off
title WorkBuddy 国内版 v2 一键恢复官方
cd /d "%~dp0"
python v2_ctl.py restore-cn
echo.
pause
