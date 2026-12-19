@echo off
python build.py
if errorlevel 1 exit /b 1
python check.py
if errorlevel 1 exit /b 1
git add .
if errorlevel 1 exit /b 1
git diff --cached --quiet
if errorlevel 2 exit /b 1
if errorlevel 1 goto commit
goto pull
:commit
git commit -m "update"
if errorlevel 1 exit /b 1
:pull
git pull --rebase
if errorlevel 1 exit /b 1
git push
if errorlevel 1 exit /b 1
