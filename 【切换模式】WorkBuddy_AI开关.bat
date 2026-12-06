@echo off
chcp 936 >nul
title WorkBuddy AI 热切换开关 (即时生效，无需重启)
cd /d "%~dp0"

:menu
cls
echo ================================================================
echo    WorkBuddy AI 破甲网关 热控制面板 (即时生效)
echo ================================================================
python "%~dp0wbai_armor_ctl.py" --config
echo.
echo   [1] 自动单向分流 (auto，推荐默认)
echo   [2] 纯净直通模式 (passthrough，完全不改写/不拦截)
echo   [3] 专注写作模式 (fiction)
echo   [4] 专注工程模式 (security)
echo   [5] 锁定界面所选模型 (默认，绝不静默切模型)
echo   [6] 允许重试时兜底切换其他模型
echo   [7] 开启复合需求自动拆单拼装 (默认)
echo   [8] 关闭复合需求自动拆单拼装
echo   [9] 开启系统提示瘦身模式 (默认，低思考开销)
echo   [10] 关闭系统提示瘦身模式 (恢复完整引导框)
echo   [11] 开启自愈词表替换 (默认)
echo   [12] 关闭自愈词表替换 (原词直出不改词)
echo   [0] 退出
echo ================================================================
set /p "CH=请选择编号: "
if "%CH%"=="1" python "%~dp0wbai_armor_ctl.py" --mode auto
if "%CH%"=="2" python "%~dp0wbai_armor_ctl.py" --mode passthrough
if "%CH%"=="3" python "%~dp0wbai_armor_ctl.py" --mode fiction
if "%CH%"=="4" python "%~dp0wbai_armor_ctl.py" --mode security
if "%CH%"=="5" python "%~dp0wbai_armor_ctl.py" --lock-model
if "%CH%"=="6" python "%~dp0wbai_armor_ctl.py" --unlock-model
if "%CH%"=="7" python "%~dp0wbai_armor_ctl.py" --decompose on
if "%CH%"=="8" python "%~dp0wbai_armor_ctl.py" --decompose off
if "%CH%"=="9" python "%~dp0wbai_armor_ctl.py" --slim on
if "%CH%"=="10" python "%~dp0wbai_armor_ctl.py" --slim off
if "%CH%"=="11" python "%~dp0wbai_armor_ctl.py" --reframe on
if "%CH%"=="12" python "%~dp0wbai_armor_ctl.py" --reframe off
if "%CH%"=="0" goto :eof
echo.
pause
goto :menu
