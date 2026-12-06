@echo off
title WorkBuddyAI-Armor v2 网关服务
cd /d "%~dp0"
echo 正在启动 WorkBuddyAI-Armor v2 网关...
echo 控制台地址: http://127.0.0.1:18799/__ui
echo.
node v2_gateway.mjs
pause
