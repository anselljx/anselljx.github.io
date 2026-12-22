@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 goto directory_failed
call "%~dp0python-env.bat"
if errorlevel 1 goto python_failed
set "message=%~1"
if "%message%"=="" set "message=update"
"%PYTHON_EXE%" clean_images.py
if errorlevel 1 goto clean_images_failed
"%PYTHON_EXE%" make_favicon.py
if errorlevel 1 goto make_favicon_failed
"%PYTHON_EXE%" -m pytest
if errorlevel 1 goto pytest_failed
"%PYTHON_EXE%" build.py
if errorlevel 1 goto build_failed
"%PYTHON_EXE%" check.py
if errorlevel 1 goto check_failed
"%PYTHON_EXE%" check.py --privacy
if errorlevel 1 goto privacy_failed
git add .
if errorlevel 1 goto add_failed
git diff --cached --quiet
if errorlevel 2 goto diff_failed
if errorlevel 1 goto commit
echo No changes to commit.
exit /b 0
:commit
git commit -m "%message%"
if errorlevel 1 goto commit_failed
git pull --rebase
if errorlevel 1 goto pull_failed
git push
if errorlevel 1 goto push_failed
exit /b 0
:clean_images_failed
echo Error: clean_images.py failed.
exit /b 1
:make_favicon_failed
echo Error: make_favicon.py failed.
exit /b 1
:pytest_failed
echo Error: pytest failed.
exit /b 1
:build_failed
echo Error: build.py failed.
exit /b 1
:check_failed
echo Error: check.py failed.
exit /b 1
:privacy_failed
echo Error: privacy check failed.
exit /b 1
:add_failed
echo Error: git add failed.
exit /b 1
:diff_failed
echo Error: git diff failed.
exit /b 1
:commit_failed
echo Error: git commit failed.
exit /b 1
:pull_failed
echo Error: git pull --rebase failed.
exit /b 1
:push_failed
echo Error: git push failed.
exit /b 1
:directory_failed
echo Error: could not open the project directory.
exit /b 1
:python_failed
echo Error: Python initialization failed.
exit /b 1
