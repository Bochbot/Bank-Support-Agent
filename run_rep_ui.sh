#!/bin/bash

# Start the Representative UI (Streamlit)
# Make sure the FastAPI backend is running first on port 8000

echo "Starting Customer Service Representative UI..."
echo "Make sure the FastAPI backend is running on http://localhost:8000"
echo ""
echo "Access the UI at: http://localhost:8501"
echo ""

streamlit run src/ui/rep_interface.py --server.port 8501
