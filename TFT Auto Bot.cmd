@echo off
setlocal
pushd "%~dp0" || exit /b 1
py -3.11 -I -c "import sys; sys.exit(sys.maxsize < 2**32)" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -I -B -X utf8 "start_bot.py" %*
) else (
    python -I -c "import sys; sys.exit(sys.version_info[:2] != (3,11) or sys.maxsize < 2**32)" >nul 2>&1
    if errorlevel 1 (
        echo Please install Python 3.11 64-bit with the Python Launcher, then try again.
        pause
        popd
        exit /b 1
    )
    python -I -B -X utf8 "start_bot.py" %*
)
set "result=%errorlevel%"
popd
exit /b %result%
