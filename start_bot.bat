@echo off
setlocal EnableDelayedExpansion

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found.
    echo Install Python and make sure it is available in PATH.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo Failed to create virtual environment.
        pause
        exit /b 1
    )
)

set "PYTHON_EXE=%CD%\.venv\Scripts\python.exe"

echo Installing dependencies...
"%PYTHON_EXE%" -m pip install --upgrade pip >nul
"%PYTHON_EXE%" -m pip install -e .
if errorlevel 1 (
    echo Failed to install dependencies.
    pause
    exit /b 1
)

if not exist ".env" (
    echo.
    echo No .env file found. Initial setup is required.
    set /p BOT_TOKEN=Enter your Telegram bot token: 
    if "!BOT_TOKEN!"=="" (
        echo Bot token is required.
        pause
        exit /b 1
    )

    > ".env" echo TELEGRAM_BOT_TOKEN=!BOT_TOKEN!
    >> ".env" echo BOT_DB_PATH=data/file_archive.db
    >> ".env" echo LOG_LEVEL=INFO
    echo .env created.
)

echo Starting Telegram File Bot...
"%PYTHON_EXE%" run.py
set "EXIT_CODE=%ERRORLEVEL%"

if not "%EXIT_CODE%"=="0" (
    echo.
    echo Bot stopped with exit code %EXIT_CODE%.
)

pause
exit /b %EXIT_CODE%
