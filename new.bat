@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 goto directory_failed
call "%~dp0python-env.bat"
if errorlevel 1 goto python_failed
"%PYTHON_EXE%" new.py %*
set "result=%errorlevel%"
if not "%result%"=="0" echo Error: new.py failed.
if "%~1"=="" pause
exit /b %result%
:directory_failed
echo Error: could not open the project directory.
exit /b 1
:python_failed
echo Error: Python initialization failed.
exit /b 1
