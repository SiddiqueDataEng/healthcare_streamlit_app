@echo off
echo ========================================
echo Healthcare Analytics Platform
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo Please run 'setup.bat' first to set up the project.
    pause
    exit /b 1
)

echo Starting application...
echo.
echo The application will open in your default browser.
echo Press Ctrl+C to stop the server.
echo.

REM Activate virtual environment and run Streamlit
call venv\Scripts\activate.bat
streamlit run app.py

pause
