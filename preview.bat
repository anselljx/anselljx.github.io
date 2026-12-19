@echo off
if exist dev.py (
  python dev.py
  exit /b
)
python clean_images.py
if errorlevel 1 exit /b 1
python build.py
if errorlevel 1 exit /b 1
start "Preview Server" cmd /k "python -m http.server 8000"
timeout /t 1 /nobreak >nul
start "" "http://localhost:8000"
