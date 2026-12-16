@echo off
cd /d "%~dp0"
python ejecutar_todo.py
if errorlevel 1 pause
