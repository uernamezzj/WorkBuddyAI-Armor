@echo off
chcp 936 >nul
title WorkBuddy Armor v4.1 全栈部署
cd /d "%~dp0"
echo [WorkBuddy Armor v4.1] 正在对检测到的 WorkBuddy / WorkBuddyAI 执行全套部署...
python v41_ctl.py install --edition both --scope all --kill-running
if errorlevel 1 (
    echo [提示] 部署过程中存在警告或失败，请检查上方输出（如客户端装在 Program Files 请右键管理员运行）。
) else (
    echo [OK] 部署完成，正在执行全链路体检...
    python v41_ctl.py inspect
)
pause
