@echo off
setlocal
title TFT Auto Bot
pushd "%~dp0.." || exit /b 1
if not exist ".venv\Scripts\python.exe" goto missing
if not exist ".venv\Scripts\pythonw.exe" goto missing
if not exist "start_bot.py" goto missing
if /i "%~1"=="--check" goto check
start "" ".venv\Scripts\pythonw.exe" -I -B -X utf8 "start_bot.py" --run
goto finish
:check
".venv\Scripts\python.exe" -I -B -X utf8 "start_bot.py" --check
:finish
set "result=%errorlevel%"
popd
exit /b %result%
:missing
echo Hay chay "01 - Cai thu vien.cmd" truoc, sau do mo lai file 02.
if /i not "%~1"=="--check" pause
popd
exit /b 1
