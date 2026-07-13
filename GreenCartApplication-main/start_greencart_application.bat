@echo off
title 🌱 GreenCart Launcher
color 0a
cd /d "%~dp0"

if not exist dist\run_greencart_application.exe (
    echo ⚠️ No EXE found — building automatically...
    call build_portable.bat
)

call venv\Scripts\activate

echo ✅ Virtual environment activated.
echo.

:: Ensure reportlab is available
python -m pip install reportlab >nul 2>&1

cd GreenCartApplication

echo 🚀 Starting Django server...
python manage.py runserver


exit /b