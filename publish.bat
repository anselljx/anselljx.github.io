@echo off
setlocal
set "message=%~1"
if "%message%"=="" set "message=update"
powershell -NoProfile -ExecutionPolicy Bypass -Command "python clean_images.py"
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -Command "python make_favicon.py"
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -Command "python -m pytest"
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -Command "python build.py"
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -Command "python check.py"
if errorlevel 1 goto fail
powershell -NoProfile -ExecutionPolicy Bypass -Command "python check.py --privacy"
if errorlevel 1 goto fail
git add .
if errorlevel 1 goto fail
git diff --cached --quiet
if errorlevel 2 goto fail
if errorlevel 1 goto commit
goto pull
:commit
git commit -m "%message%"
if errorlevel 1 goto fail
:pull
git pull --rebase
if errorlevel 1 goto fail
git push
if errorlevel 1 goto fail
exit /b 0
:fail
echo 发布失败，请检查上面的输出。
exit /b 1
