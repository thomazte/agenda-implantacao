@echo off
cd /d "%~dp0.."

where py >nul 2>&1
if %errorlevel% equ 0 (set PY=py) else (set PY=python)
%PY% src\agenda_supervisor.py
pause
