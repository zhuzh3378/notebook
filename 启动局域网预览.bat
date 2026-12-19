@echo off
cd /d "%~dp0"
title Conic Notes - LAN Preview
echo Starting local preview server...
echo Keep this window open. Press Ctrl+C or close it to stop.
echo.
set "PY=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" serve.py %1
echo.
echo Server stopped. Press any key to close.
pause >nul
