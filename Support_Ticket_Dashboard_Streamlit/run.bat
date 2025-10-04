@echo off
echo Starting Support Ticket Analytics Dashboard (Streamlit Version)...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo Installing requirements...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error: Failed to install requirements
    pause
    exit /b 1
)

REM Download spaCy model (optional - comment out if not using real spaCy features)
echo Downloading spaCy model (optional)...
python -m spacy download en_core_web_sm 2>nul
if %errorlevel% neq 0 (
    echo Note: spaCy model download failed - using simulated NLP features
)

REM Start the Streamlit application
echo.
echo Starting Streamlit application...
echo Dashboard will be available at: http://localhost:8501
echo Press Ctrl+C to stop the server
echo.
echo IMPORTANT: Use 'streamlit run app.py' not 'python app.py'
echo.
streamlit run app.py --server.port 8501 --server.address localhost

pause
