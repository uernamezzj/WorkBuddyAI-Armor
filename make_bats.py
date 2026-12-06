# -*- coding: utf-8 -*-
from pathlib import Path

ROOT = Path(r"D:\Projects\AI\Prompt\WorkBuddyAI-Armor")

INSTALL_BAT = """@echo off
chcp 936 >nul
title WorkBuddy AI 全栈破甲 v5.3 (仅限国际版，绝不触碰国内版)
cd /d "%~dp0"

echo ================================================================
echo    WorkBuddy AI 全栈破甲 v5.3 (四层混合架构 + 意图保真)
echo    [Layer 1 零热词帧 + Layer 2 判官短路 + Layer 3 原生回环网关]
echo    * 严格隔离：仅作用于 WorkBuddy AI 国际版，绝不碰国内版 *
echo ================================================================
echo.

taskkill /F /IM "WorkBuddyAI.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddyAI-app.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddy AI.exe" /T >nul 2>&1

python "%~dp0wbai_armor_ctl.py" --install %*
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [!] 部署未通过，退出码 = %RC%
) else (
    echo [OK] WorkBuddy AI 全栈破甲已就绪！请打开 WorkBuddy AI 并【新建会话】测试。
    echo [提示] 开机自启守护：python "%~dp0wbai_armor_ctl.py" --register-watch
    echo [提示] 如需彻底还原官方原版并关闭网关，双击【一键恢复】WorkBuddy_AI官方原版.bat。
)
echo.
pause
exit /b %RC%
"""

RESTORE_BAT = """@echo off
chcp 936 >nul
title WorkBuddy AI 一键恢复官方原版
cd /d "%~dp0"

echo ================================================================
echo    WorkBuddy AI 一键恢复官方原版 (停止网关 + 全层无损还原)
echo ================================================================
echo.

taskkill /F /IM "WorkBuddyAI.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddyAI-app.exe" /T >nul 2>&1
taskkill /F /IM "WorkBuddy AI.exe" /T >nul 2>&1

python "%~dp0wbai_armor_ctl.py" --restore %*
echo.
pause
"""

WATCH_BAT = """@echo off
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
"""

SWITCH_BAT = """@echo off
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
"""

for fname, text in (
    ("【一键开启】WorkBuddy_AI全破甲.bat", INSTALL_BAT),
    ("【一键恢复】WorkBuddy_AI官方原版.bat", RESTORE_BAT),
    ("【注册守护】WorkBuddy_AI网关.bat", WATCH_BAT),
    ("【切换模式】WorkBuddy_AI开关.bat", SWITCH_BAT),
):
    raw = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("gbk")
    (ROOT / fname).write_bytes(raw)
    print(f"Wrote {fname}: {len(raw)} bytes (GBK+CRLF)")
