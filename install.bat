@echo off
title Hand Mouse

cd /d "%~dp0"

python -m venv .venv

call ".venv\Scripts\activate.bat"

python -m pip install --upgrade pip

python -m pip install mediapipe opencv-python pyautogui pillow

python hand_mouse.py

pause