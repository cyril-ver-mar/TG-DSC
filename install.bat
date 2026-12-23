@echo off
setlocal
cd /d "%~dp0"
py -3.11 -m venv venv 2>nul || py -3 -m venv venv
venv\Scripts\python -m pip install --upgrade pip
venv\Scripts\pip install -r requirements.txt
echo Install finished. Run run.bat
