@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 一键还原官方
cd /d "%~dp0"
echo [WorkBuddy Armor v4.1] 正在还原静态模板、Layer 2 补丁与网关路由...
python v41_ctl.py restore --edition both --scope all --kill-running
python v41_ctl.py inspect
pause
