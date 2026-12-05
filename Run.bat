@echo off
title Hand Mouse

cd /d "%~dp0"

call ".venv\Scripts\activate.bat"

python hand_mouse.py

pause