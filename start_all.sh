#!/bin/bash

# Customer Service Support System - Start All Services
# This script starts the FastAPI backend and both Streamlit UIs

echo "========================================"
echo "Customer Service Support System"
echo "========================================"
echo ""
echo "Starting all services..."
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "ERROR: .env file not found!"
    echo ""
    echo "Please create a .env file with your OpenAI API key:"
    echo "OPENAI_API_KEY=your_key_here"
    echo ""
    exit 1
fi

# Start FastAPI backend
echo "[1/3] Starting FastAPI Backend on port 8000..."
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 &
FASTAPI_PID=$!
sleep 3

# Start Rep UI
echo "[2/3] Starting Representative UI on port 8501..."
python -m streamlit run src/ui/rep_interface.py --server.port 8501 &
REP_UI_PID=$!
sleep 3

# Start Manager Dashboard
echo "[3/3] Starting Manager Dashboard on port 8502..."
python -m streamlit run src/ui/manager_dashboard.py --server.port 8502 &
DASHBOARD_PID=$!
sleep 2

echo ""
echo "========================================"
echo "All services are running!"
echo "========================================"
echo ""
echo "Access the application at:"
echo "  - FastAPI Backend:      http://localhost:8000"
echo "  - API Documentation:    http://localhost:8000/docs"
echo "  - Representative UI:    http://localhost:8501"
echo "  - Manager Dashboard:    http://localhost:8502"
echo ""
echo "Process IDs:"
echo "  - FastAPI: $FASTAPI_PID"
echo "  - Rep UI: $REP_UI_PID"
echo "  - Dashboard: $DASHBOARD_PID"
echo ""
echo "Press Ctrl+C to stop all services..."
echo ""

# Wait for Ctrl+C
trap "echo ''; echo 'Stopping all services...'; kill $FASTAPI_PID $REP_UI_PID $DASHBOARD_PID 2>/dev/null; exit" INT

# Keep script running
wait
