@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 goto directory_failed
call "%~dp0python-env.bat"
if errorlevel 1 goto python_failed
"%PYTHON_EXE%" delete.py %*
if errorlevel 1 goto failed
exit /b 0
:failed
echo Error: delete.py failed.
exit /b 1
:directory_failed
echo Error: could not open the project directory.
exit /b 1
:python_failed
echo Error: Python initialization failed.
exit /b 1
