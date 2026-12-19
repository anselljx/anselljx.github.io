@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -Command "python delete.py %*"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Error: delete.py failed.
exit /b 1
