@echo off
setlocal
title TFT Auto Bot - Cai thu vien
pushd "%~dp0.." || exit /b 1
echo Dang kiem tra va cai thu vien cho TFT Auto Bot...
py -3.11 -I -c "import sys; sys.exit(sys.maxsize < 2**32)" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -I -B -X utf8 "start_bot.py" --install
) else (
    python -I -c "import sys; sys.exit(sys.version_info[:2] != (3,11) or sys.maxsize < 2**32)" >nul 2>&1
    if errorlevel 1 (
        echo Please install Python 3.11 64-bit with the Python Launcher, then try again.
        if /i not "%~1"=="--quiet" pause
        popd
        exit /b 1
    )
    python -I -B -X utf8 "start_bot.py" --install
)
set "result=%errorlevel%"
popd
if "%result%"=="0" (
    echo Da san sang. Hay mo "02 - Chay TFT Auto Bot.cmd".
) else (
    echo Cai dat that bai. Kiem tra thong bao phia tren.
)
if /i not "%~1"=="--quiet" pause
exit /b %result%
