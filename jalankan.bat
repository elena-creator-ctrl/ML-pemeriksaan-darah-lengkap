@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
%PY% -m pip install -r requirements.txt
if errorlevel 1 goto gagal
start "" cmd /c "timeout /t 6 >nul & start http://127.0.0.1:5000"
%PY% run.py
:gagal
pause
