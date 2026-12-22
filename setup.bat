@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 goto directory_failed
call "%~dp0python-env.bat"
if errorlevel 1 goto python_failed
git config core.hooksPath .githooks
if errorlevel 1 goto git_failed
"%PYTHON_EXE%" -m pip install -r requirements.txt -r requirements-dev.txt
if errorlevel 1 goto pip_failed
exit /b 0
:git_failed
echo Error: git config failed.
exit /b 1
:pip_failed
echo Error: pip install failed.
exit /b 1
:directory_failed
echo Error: could not open the project directory.
exit /b 1
:python_failed
echo Error: Python initialization failed.
exit /b 1
