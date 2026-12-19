@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -Command "python new.py %*"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Error: new.py failed.
exit /b 1
