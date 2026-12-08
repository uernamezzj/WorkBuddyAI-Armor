@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "_WB_PY="

if defined WB_PYTHON (
    call :CHECK_PY "%WB_PYTHON%"
    if not errorlevel 1 (
        set "_WB_PY=%WB_PYTHON%"
        goto FOUND
    )
)

rem 1) PATH 中的真实 python（跳过 WindowsApps 占位符）
for /f "delims=" %%P in ('where python 2^>nul') do (
    echo "%%P" | findstr /I "\\Microsoft\\WindowsApps\\" >nul
    if errorlevel 1 (
        call :CHECK_PY "%%P"
        if not errorlevel 1 (
            set "_WB_PY=%%P"
            goto FOUND
        )
    )
)

rem 2) Windows Python Launcher (py -3)
for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable if sys.version_info>=(3,9) else '')" 2^>nul') do (
    if not "%%P"=="" (
        call :CHECK_PY "%%P"
        if not errorlevel 1 (
            set "_WB_PY=%%P"
            goto FOUND
        )
    )
)

rem 3) 已缓存精简版与常见 Python 安装目录
for %%C in (
    "%LOCALAPPDATA%\WorkBuddyArmor\python-embed\python.exe"
    "%~dp0_runtime\python-embed\python.exe"
) do (
    if exist %%C (
        call :CHECK_PY %%C
        if not errorlevel 1 (
            set "_WB_PY=%%~C"
            goto FOUND
        )
    )
)

for %%B in (
    "%LOCALAPPDATA%\Programs\Python"
    "%ProgramFiles%"
    "%ProgramFiles(x86)%"
    "C:"
    "D:"
) do (
    if exist "%%~B" (
        for /f "delims=" %%D in ('dir /b /ad /o-n "%%~B\Python3*" 2^>nul') do (
            if exist "%%~B\%%D\python.exe" (
                call :CHECK_PY "%%~B\%%D\python.exe"
                if not errorlevel 1 (
                    set "_WB_PY=%%~B\%%D\python.exe"
                    goto FOUND
                )
            )
        )
    )
)

rem 4) 1/2/3 均未找到，自动下载官方精简便携版 Python 3.13.5（约 11 MB）
echo [提示] 未检测到可用的本机 Python 3.9+，正在自动下载官方精简便携版 Python 3.13.5（约 11 MB）...
for /f "delims=" %%P in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0_ensure_python.ps1" -BaseDir "%~dp0"') do (
    set "_WB_PY=%%P"
)

if defined _WB_PY (
    call :CHECK_PY "%_WB_PY%"
    if not errorlevel 1 (
        echo [OK] 精简便携版 Python 3.13.5 已就绪: %_WB_PY%
        goto FOUND
    )
)

echo [错误] 未检测到可用的 Python 3.9+，且自动下载精简便携版失败（请检查网络连接）。
echo        您也可手动安装 Python 3.10+ 并勾选 "Add python.exe to PATH" 后重试。
endlocal
exit /b 1

:CHECK_PY
"%~1" -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
exit /b %errorlevel%

:FOUND
endlocal & set "WB_PYTHON=%_WB_PY%"
exit /b 0
