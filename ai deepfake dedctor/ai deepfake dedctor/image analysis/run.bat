@echo off
SETLOCAL EnableDelayedExpansion

title NeuralVerify - AI Deepfake Detector

echo ========================================================
echo          NEURALVERIFY - AI DEEPFAKE DETECTOR
echo ========================================================
echo.
echo  [SYSTEM] Initializing Forensic Analysis Environment...
echo.

:: Get the directory of the script
SET "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: Check for Python
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

:: Virtual environment management
IF NOT EXIST ".venv" (
    echo [INFO] Virtual environment not found. Creating...
    python -m venv .venv
    IF !ERRORLEVEL! NEQ 0 (
        echo [ERROR] Failed to create virtual environment. 
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created.
)

:: Activation
echo [INFO] Activating virtual environment...
CALL .venv\Scripts\activate

:: Dependency Check
echo [INFO] Verifying local dependencies...
python -c "import flask, PIL, transformers" >nul 2>&1
IF !ERRORLEVEL! NEQ 0 (
    echo [INFO] Dependencies missing. Starting installation...
    echo [INFO] This includes heavy ML libraries and may take a few minutes.
    pip install flask pillow transformers torch
    IF !ERRORLEVEL! NEQ 0 (
        echo [ERROR] Dependency installation failed. Check your internet connection.
        pause
        exit /b 1
    )
    echo [SUCCESS] Dependencies installed.
)

:: Final Launch
echo.
echo [SYSTEM] Launching NeuralVerify Application...
echo [INFO] The model (750MB+) will load into memory on the first run.
echo [INFO] Once started, visit: http://127.0.0.1:5000
echo.
echo --------------------------------------------------------

python app.py

IF !ERRORLEVEL! NEQ 0 (
    echo.
    echo [CRITICAL] Application execution interrupted.
    pause
)

CALL deactivate
echo [SYSTEM] Session Terminated.
pause
