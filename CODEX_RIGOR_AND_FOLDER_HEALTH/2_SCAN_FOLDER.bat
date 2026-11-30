@echo off
setlocal
set "taskroot=%~1"
if not defined taskroot set /p "taskroot=Folder to inspect: "
python "%~dp0.BACKSIDE\ENGINE\folder_health.py" scan "%taskroot%"
pause
