@echo off
REM Customer Service Support System - Start All Services
REM This script starts the FastAPI backend and both Streamlit UIs

echo ========================================
echo Customer Service Support System
echo ========================================
echo.
echo Starting all services...
echo.
echo Press Ctrl+C in any window to stop a service
echo.

REM Check if .env file exists
if not exist .env (
    echo ERROR: .env file not found!
    echo.
    echo Please create a .env file with your OpenAI API key:
    echo OPENAI_API_KEY=your_key_here
    echo.
    pause
    exit /b 1
)

REM Start FastAPI backend
echo [1/3] Starting FastAPI Backend on port 8000...
start "FastAPI Backend" cmd /k "python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak > nul

REM Start Rep UI
echo [2/3] Starting Representative UI on port 8501...
start "Rep UI" cmd /k "python -m streamlit run src/ui/rep_interface.py --server.port 8501"
timeout /t 3 /nobreak > nul

REM Start Manager Dashboard
echo [3/3] Starting Manager Dashboard on port 8502...
start "Manager Dashboard" cmd /k "python -m streamlit run src/ui/manager_dashboard.py --server.port 8502"
timeout /t 2 /nobreak > nul

echo.
echo ========================================
echo All services are starting!
echo ========================================
echo.
echo Access the application at:
echo   - FastAPI Backend:      http://localhost:8000
echo   - API Documentation:    http://localhost:8000/docs
echo   - Representative UI:    http://localhost:8501
echo   - Manager Dashboard:    http://localhost:8502
echo.
echo Three command windows will open - one for each service.
echo Close those windows to stop the services.
echo.
pause
