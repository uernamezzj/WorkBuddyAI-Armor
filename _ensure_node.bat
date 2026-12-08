@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "_WB_ND="

if defined WB_NODE (
    "%WB_NODE%" -v >nul 2>nul
    if not errorlevel 1 (
        set "_WB_ND=%WB_NODE%"
        goto FOUND
    )
)

for /f "delims=" %%N in ('where node 2^>nul') do (
    "%%N" -v >nul 2>nul
    if not errorlevel 1 (
        set "_WB_ND=%%N"
        goto FOUND
    )
)

for %%C in (
    "%ProgramFiles%\nodejs\node.exe"
    "%ProgramFiles(x86)%\nodejs\node.exe"
    "D:\NodeJS\node.exe"
) do (
    if exist %%C (
        %%C -v >nul 2>nul
        if not errorlevel 1 (
            set "_WB_ND=%%~C"
            goto FOUND
        )
    )
)

for %%H in (
    "%USERPROFILE%\.workbuddy\binaries\node\versions"
    "%USERPROFILE%\.workbuddy-ai\binaries\node\versions"
) do (
    if exist "%%~H" (
        for /f "delims=" %%D in ('dir /b /ad /o-n "%%~H" 2^>nul') do (
            if exist "%%~H\%%D\node.exe" (
                "%%~H\%%D\node.exe" -v >nul 2>nul
                if not errorlevel 1 (
                    set "_WB_ND=%%~H\%%D\node.exe"
                    goto FOUND
                )
            )
        )
    )
)

endlocal
exit /b 1

:FOUND
endlocal & set "WB_NODE=%_WB_ND%"
exit /b 0
