@echo off
title WorkBuddyAI-Armor v2 Ò»¼ü¿ª¹Ø
cd /d "%~dp0"
python v2_ctl.py toggle
echo.
python v2_ctl.py status
echo.
pause
