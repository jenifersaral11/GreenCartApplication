@echo off
title 🌱 Build GreenCart Portable App (Full Clean Rebuild)
color 0a
cd /d "%~dp0"

echo ===================================================
echo         🌱  Building GreenCart Portable App
echo ===================================================
echo.

:: 🧹 CLEAN OLD FILES
echo 🔥 Removing old environment, builds, and caches...
rmdir /s /q venv 2>nul
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q *.spec 2>nul

for /r %%f in (*.pyc) do del "%%f" >nul 2>nul
for /d %%d in (pycache) do rmdir /s /q "%%d" >nul 2>nul

echo.
echo ===================================================
echo 🧩 Creating New Virtual Environment
echo ===================================================
python -m venv venv
call venv\Scripts\activate

echo.
echo ===================================================
echo 📦 Installing all required packages
echo ===================================================

python -m pip install -U pip setuptools wheel

:: ✅ Core
pip install django pyinstaller

:: ✅ PDF & Image
pip install reportlab pillow xhtml2pdf weasyprint

:: ✅ Utilities
pip install requests python-dotenv whitenoise

:: ✅ DB & Excel
pip install psycopg2-binary mysqlclient sqlite-utils pandas openpyxl

:: ✅ Django helpers
pip install django-crispy-forms django-filter

echo.
echo ===================================================
echo 🚀 Building fresh EXE
echo ===================================================

pyinstaller --noconfirm --onefile ^
 --name run_greencart_application ^
 --add-data "templates;templates" ^
 --add-data "static;static" ^
 --add-data "GreenCartApplication;GreenCartApplication" ^
 --hidden-import=marketplace ^
 --hidden-import=GreenCartApplication ^
 --hidden-import=reportlab ^
 --hidden-import=pillow ^
 run_greencart_application.py

pyinstaller --onefile run_greencart_application.py
echo.
pause
exit /b