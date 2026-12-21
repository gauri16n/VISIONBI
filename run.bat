@echo off
setlocal
title VisionBI - AI Data Analyst
cd /d "%~dp0"

echo ==============================================
echo   VisionBI - AI Data Analyst
echo ==============================================
echo.

REM --- Check Python is installed ---
where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python was not found.
    echo         Install Python and re-run this file.
    echo.
    pause
    exit /b 1
)

REM --- Install dependencies the first time ---
python -m pip show streamlit >nul 2>nul
if errorlevel 1 (
    echo [SETUP] First run detected - installing dependencies...
    echo         This can take a minute or two.
    echo.
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] pip install failed. Check your Python environment and internet connection.
        echo.
        pause
        exit /b 1
    )
    echo.
)

echo [START] Opening VisionBI in your browser...
echo [START] Press Ctrl+C in this window to stop the server.
echo.
start "" "http://localhost:8501"
python -m streamlit run app.py --server.headless true

echo.
echo Server stopped.
pause
