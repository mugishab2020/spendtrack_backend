#!/bin/bash

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Start the FastAPI server
uvicorn app.main:app --host ${HOST:-0.0.0.0} --port ${PORT:-8000} --reload
