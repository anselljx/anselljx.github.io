@echo off
setlocal
git config core.hooksPath .githooks
if errorlevel 1 goto git_failed
powershell -NoProfile -ExecutionPolicy Bypass -Command "python -m pip install -r requirements.txt -r requirements-dev.txt"
if errorlevel 1 goto pip_failed
exit /b 0
:git_failed
echo Error: git config failed.
exit /b 1
:pip_failed
echo Error: pip install failed.
exit /b 1
