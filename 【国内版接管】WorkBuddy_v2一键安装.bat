@echo off
title WorkBuddy 国内版 v2 一键接管
cd /d "%~dp0"
python v2_ctl.py install-cn
echo.
python v2_ctl.py status
echo.
echo 提示: 接管后请重启一次国内版 WorkBuddy 使新地址生效。
pause
