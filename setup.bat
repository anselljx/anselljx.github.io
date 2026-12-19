@echo off
git config core.hooksPath .githooks
if errorlevel 1 exit /b 1
powershell -NoProfile -ExecutionPolicy Bypass -Command "python -m pip install -r requirements.txt -r requirements-dev.txt"
if errorlevel 1 exit /b 1
