@echo off
rem 工位钓鱼启动脚本：优先使用工程内 .venv，否则用系统 Python
cd /d "%~dp0"
set PY=python
if exist .venv\Scripts\python.exe set PY=.venv\Scripts\python.exe
"%PY%" -X utf8 app.pyw
if errorlevel 1 pause
