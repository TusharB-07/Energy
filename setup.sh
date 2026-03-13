
#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

echo "--- Energy Forecast Project Setup ---"

# --- 1. Create Virtual Environment ---
echo "Removing existing virtual environment if it exists..."
rm -rf venv
echo "Creating Python virtual environment in 'venv' using python3.12..."
    python3.12 -m venv venv
# --- 2. Activate Virtual Environment and Install Requirements ---
echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies from backend/requirements.txt..."
pip install -r backend/requirements.txt

# --- 3. Generate Synthetic Data ---
echo "Running script to generate synthetic load data..."
python backend/data/generate_synthetic_data.py

# --- 4. Train Models ---
echo "Running script to train ARIMA and LSTM models..."
echo "This may take several minutes depending on your machine."
python backend/train.py

# --- 5. Start Backend Server ---
echo "--- Setup Complete! ---"
echo "Starting the FastAPI backend server on http://localhost:8000"
echo "You can now start the frontend in a separate terminal (cd frontend && npm install && npm start)"
echo "Press CTRL+C to stop the server."

uvicorn backend.main:app --host 0.0.0.0 --port 8000
