#!/bin/bash

# Start the Manager Dashboard (Streamlit)
# Make sure the FastAPI backend is running first on port 8000

echo "Starting Manager Dashboard..."
echo "Make sure the FastAPI backend is running on http://localhost:8000"
echo ""
echo "Access the dashboard at: http://localhost:8502"
echo ""

streamlit run src/ui/manager_dashboard.py --server.port 8502
