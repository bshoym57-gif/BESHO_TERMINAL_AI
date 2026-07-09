@echo off
chcp 65001 > nul
title BESHOY MAGDY AI Terminal — Build EXE
echo.
echo  Building BESHOY MAGDY AI Terminal v2.0...
echo  ───────────────────────────────────────────
echo.
python --version >nul 2>&1
if errorlevel 1 ( echo  [ERROR] Python not found. Install from python.org & pause & exit /b 1 )
echo  [1/3] Installing dependencies...
pip install PyQt5 requests pyinstaller --quiet
echo  [2/3] Building EXE...
pyinstaller --onefile --windowed --name "BESHOY_MAGDY_AI_Terminal" ^
  --hidden-import PyQt5 --hidden-import PyQt5.QtWidgets ^
  --hidden-import PyQt5.QtCore --hidden-import PyQt5.QtGui ^
  --hidden-import requests main.py
echo  [3/3] Cleaning...
rmdir /s /q build >nul 2>&1 & del /q *.spec >nul 2>&1
echo.
echo  DONE!  EXE is at:  dist\BESHOY_MAGDY_AI_Terminal.exe
echo  ───────────────────────────────────────────
pause
