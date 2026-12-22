@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 goto directory_failed
call "%~dp0python-env.bat"
if errorlevel 1 goto python_failed
"%PYTHON_EXE%" clean_images.py
if errorlevel 1 goto clean_images_failed
"%PYTHON_EXE%" make_favicon.py
if errorlevel 1 goto make_favicon_failed
"%PYTHON_EXE%" build.py --drafts
if errorlevel 1 goto build_failed
start "Preview Server" "%PYTHON_EXE%" -m http.server 8000 --directory dist
if errorlevel 1 goto server_failed
ping -n 2 127.0.0.1 >nul
if errorlevel 1 goto wait_failed
start "" "http://localhost:8000"
if errorlevel 1 goto browser_failed
exit /b 0
:clean_images_failed
echo Error: clean_images.py failed.
exit /b 1
:make_favicon_failed
echo Error: make_favicon.py failed.
exit /b 1
:build_failed
echo Error: build.py failed.
exit /b 1
:server_failed
echo Error: preview server failed to start.
exit /b 1
:wait_failed
echo Error: preview server wait failed.
exit /b 1
:browser_failed
echo Error: could not open browser.
exit /b 1
:directory_failed
echo Error: could not open the project directory.
exit /b 1
:python_failed
echo Error: Python initialization failed.
exit /b 1
