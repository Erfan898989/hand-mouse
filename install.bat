@echo off
setlocal
title Hand Mouse - Setup

cd /d "%~dp0"

echo ========================================
echo          HAND MOUSE - SETUP
echo ========================================
echo.

if not exist "hand_mouse.py" (
    echo ERROR: hand_mouse.py was not found in:
    echo %CD%
    echo.
    pause
    exit /b 1
)

if exist ".venv\Scripts\python.exe" (
    echo Existing virtual environment found. Reusing it...
) else (
    echo Creating virtual environment...

    where py >nul 2>nul
    if not errorlevel 1 (
        py -3.12 -m venv .venv >nul 2>nul
        if errorlevel 1 py -3.11 -m venv .venv >nul 2>nul
        if errorlevel 1 py -3.10 -m venv .venv >nul 2>nul
    )

    if not exist ".venv\Scripts\python.exe" (
        python -m venv .venv
    )

    if not exist ".venv\Scripts\python.exe" (
        echo ERROR: Could not create the virtual environment.
        echo Install Python 3.10, 3.11, or 3.12 and try again.
        pause
        exit /b 1
    )
)

set "VENV_PY=%~dp0.venv\Scripts\python.exe"

echo.
echo Checking Python version...
"%VENV_PY%" -c "import sys; print(sys.version)"
if errorlevel 1 (
    echo ERROR: The virtual environment's Python could not run.
    pause
    exit /b 1
)

echo.
echo Upgrading pip...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed.
    pause
    exit /b 1
)

echo.
echo Installing required libraries...
"%VENV_PY%" -m pip install mediapipe opencv-python pyautogui pillow
if errorlevel 1 (
    echo ERROR: Library installation failed.
    pause
    exit /b 1
)

echo.
echo Starting Hand Mouse...
"%VENV_PY%" hand_mouse.py

echo.
echo Hand Mouse has closed.
pause
endlocal
