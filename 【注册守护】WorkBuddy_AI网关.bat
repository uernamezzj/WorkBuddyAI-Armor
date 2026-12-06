@echo off
chcp 936 >nul
title WorkBuddy AI Gateway Watchdog Registration
cd /d "%~dp0"

echo ================================================================
echo    Register gateway watchdog (Run key + 5-min scheduled task)
echo    Run this manually when the agent session blocks reg/schtasks.
echo ================================================================
echo.

python "%~dp0wbai_armor_ctl.py" --register-watch
echo.
python "%~dp0wbai_armor_ctl.py" --ensure
echo.
python "%~dp0wbai_armor_ctl.py" --status
echo.
pause
