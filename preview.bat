@echo off
powershell -NoProfile -ExecutionPolicy Bypass -Command "python clean_images.py"
if errorlevel 1 exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -Command "python make_favicon.py"
if errorlevel 1 exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -Command "python build.py --drafts"
if errorlevel 1 exit /b 1
start "Preview Server" powershell -NoProfile -NoExit -Command "Set-Location dist; python -m http.server 8000"
timeout /t 1 /nobreak >nul
start "" "http://localhost:8000"
