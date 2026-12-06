@echo off
title WorkBuddyAI 国际版 v2 一键接管
cd /d "%~dp0"
python v2_ctl.py install-intl
echo.
python v2_ctl.py status
echo.
echo 提示: 接管后请重启一次国际版 WorkBuddyAI 使新地址生效。
pause
