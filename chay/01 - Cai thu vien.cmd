@echo off
setlocal
cd /d "%~dp0.." || exit /b 1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" "%PY%" -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1 && goto install
echo Dang tao moi truong Python...
py -3.11 -c "import venv" >nul 2>&1
if not errorlevel 1 (
    py -3.11 -m venv .venv || goto fail
    goto install
)
python -c "import sys, venv; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if errorlevel 1 (
    echo Can cai Python 3.11 x64 va chon Add Python to PATH.
    echo https://www.python.org/downloads/windows/
    goto fail
)
python -m venv .venv || goto fail

:install
echo Dang kiem tra va cai thu vien cho TFT Auto Bot...
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt || goto fail
"%PY%" -m pip check || goto fail
"%PY%" -B -c "import gui_tool, openpyxl, PIL, cv2, numpy, pytesseract" || goto fail
if not exist "C:\Program Files\Tesseract-OCR\tesseract.exe" echo Thieu Tesseract OCR de doc chu. Xem ok.md.
echo OK - Da cai thu vien.
if /i not "%~1"=="--auto" pause
exit /b 0

:fail
echo Cai dat that bai. Kiem tra thong bao o tren.
if /i not "%~1"=="--auto" pause
exit /b 1
