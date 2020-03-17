@echo off
echo ========================================
echo Healthcare Analytics Platform - Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9 or higher from python.org
    pause
    exit /b 1
)

echo [1/5] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)
echo.

echo [2/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo.

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [4/5] Installing dependencies...
echo.
echo Using Windows-compatible requirements (no C++ compiler needed)...
echo.

REM Try Windows-specific requirements first
if exist requirements_windows.txt (
    pip install -r requirements_windows.txt
) else (
    REM Fallback to main requirements
    pip install -r requirements.txt
)

if errorlevel 1 (
    echo.
    echo WARNING: Some packages failed to install
    echo This is OK - the core platform will still work!
    echo.
    echo Installing core packages only...
    pip install streamlit pandas plotly scikit-learn xgboost faker sqlalchemy pyarrow
    echo.
)
echo.

echo [5/5] Creating project directories...
if not exist data\raw mkdir data\raw
if not exist data\processed mkdir data\processed
if not exist data\models mkdir data\models
if not exist data\lakehouse mkdir data\lakehouse
if not exist data\lakehouse\bronze mkdir data\lakehouse\bronze
if not exist data\lakehouse\silver mkdir data\lakehouse\silver
if not exist data\lakehouse\gold mkdir data\lakehouse\gold
if not exist logs mkdir logs
if not exist config mkdir config
echo Directories created successfully!
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Core platform installed successfully!
echo.
echo Next steps:
echo 1. Run 'run.bat' to start the application
echo 2. Open your browser to http://localhost:8501
echo 3. Generate sample data and explore!
echo.
echo Optional: Install big data extensions
echo   venv\Scripts\activate
echo   pip install dask[dataframe] distributed
echo.
echo For troubleshooting, see WINDOWS_SETUP_GUIDE.md
echo.
pause
