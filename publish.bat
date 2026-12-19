@echo off
python build.py
if errorlevel 1 exit /b 1
git add .
git commit -m "update"
git pull --rebase
if errorlevel 1 exit /b 1
git push
