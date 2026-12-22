@echo off
rem Called after setlocal. Resolve Python from PATH without changing system settings.
set "PYTHON_EXE="
for /f "delims=" %%P in ('where.exe python.exe 2^>nul') do (
    call :try_python "%%P"
    if defined PYTHON_EXE goto found
)
echo Error: Python 3 was not found or could not run. Ensure python is available in PATH.
exit /b 1
:try_python
"%~1" -c "import sys; sys.exit(0 if sys.version_info.major == 3 else 1)" >nul 2>&1
if errorlevel 1 exit /b 1
set "PYTHON_EXE=%~1"
exit /b 0
:found
exit /b 0
