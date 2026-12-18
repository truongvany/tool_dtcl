@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
if not exist "web\dist\index.html" (
    echo Thieu giao dien web\dist. Hay tai lai day du repo.
    goto fail
)
if not exist ".venv\Scripts\pythonw.exe" goto install
".venv\Scripts\python.exe" -B -c "import gui_tool, openpyxl, PIL, cv2, numpy, pytesseract" >nul 2>&1
if not errorlevel 1 goto launch

:install
call "chay\01 - Cai thu vien.cmd" --auto || goto fail

:launch
if /i "%~1"=="--check" (
    echo OK - TFT Auto Bot
    exit /b 0
)
start "" ".venv\Scripts\pythonw.exe" -B "gui_tool.py" || goto fail
exit /b 0

:fail
if /i not "%~1"=="--check" pause
exit /b 1
