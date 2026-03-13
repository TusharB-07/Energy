
import asyncio
import pandas as pd
import os
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import time
from contextlib import asynccontextmanager

# Import project modules
from predict import hybrid_predict
from data_collector import get_weather_data
from train import train_models
from data.generate_synthetic_data import generate_synthetic_data

# --- App State ---
# This dictionary will hold our loaded models and other state
app_state = {
    "models_loaded": False,
    "last_trained": None,
    "models": None # Will be populated by lifespan manager
}

# --- Lifespan Management for Model Loading ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("--- Server starting up ---")
    print("Attempting to load models...")
    
    models_dir = "models"
    required_files = [
        os.path.join(models_dir, 'arima_model.pkl'),
        os.path.join(models_dir, 'lstm_model.h5'),
        os.path.join(models_dir, 'scaler.pkl'),
        os.path.join(models_dir, 'ensemble_weights.json')
    ]
    
    if all(os.path.exists(f) for f in required_files):
        try:
            # This is a placeholder; actual loading happens in predict.py
            # We just confirm they exist.
            app_state["models_loaded"] = True
            app_state["last_trained"] = time.ctime(os.path.getmtime(required_files[0]))
            print("✅ Models successfully verified.")
        except Exception as e:
            print(f"❌ Error loading models: {e}")
            app_state["models_loaded"] = False
    else:
        print("⚠️ Model files not found. The /api/forecast endpoint will be unavailable.")
        print("You can train the models by calling the /api/retrain endpoint.")

    yield
    
    # Shutdown
    print("--- Server shutting down ---")
    app_state.clear()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Predictive Energy Forecasting API",
    description="API for forecasting electricity demand using a hybrid ARIMA-LSTM model.",
    version="1.0.0",
    lifespan=lifespan
)

# --- Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    print(f"Request {request.method} {request.url.path} completed in {process_time:.4f}s")
    return response

# --- Pydantic Models for Request/Response Bodies ---
class ForecastRequest(BaseModel):
    city: str = "New York"
    is_weekend: bool = False
    weather_condition: str = "mild"

# --- API Endpoints ---

@app.get("/api/health")
async def health_check():
    """Check the health and status of the API and models."""
    return {
        "status": "ok",
        "models_loaded": app_state["models_loaded"],
        "last_trained": app_state["last_trained"]
    }

@app.post("/api/forecast")
async def get_forecast(request: ForecastRequest):
    """Generate a 24-hour energy load forecast."""
    if not app_state["models_loaded"]:
        raise HTTPException(
            status_code=503, 
            detail="Models are not loaded. Please train the models via the /api/retrain endpoint."
        )

    # 1. Get weather data
    weather_data = get_weather_data(request.city, request.weather_condition)
    
    # 2. Get recent historical data (last 168 hours for feature engineering)
    try:
        history_df = pd.read_csv('data/load_history.csv', index_col='datetime', parse_dates=True)
        recent_history = history_df.tail(168)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Historical data not found. Please generate it first.")

    # 3. Run prediction
    try:
        hourly_forecast, model_accuracy = await asyncio.to_thread(
            hybrid_predict, recent_history, weather_data
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

    # 4. Summarize results
    total_demand_gwh = sum(f['load'] for f in hourly_forecast) / 1000
    peak_load = max(f['load'] for f in hourly_forecast)
    peak_hour_data = max(hourly_forecast, key=lambda x: x['load'])
    peak_hours = [f['hour'] for f in hourly_forecast if f['is_peak']]
    
    risk_levels = [f['overload_risk'] for f in hourly_forecast]
    overall_risk = "HIGH" if "HIGH" in risk_levels else "MEDIUM" if "MEDIUM" in risk_levels else "LOW"

    # 5. Grid Allocation Logic (example)
    grid_allocation = {
        "baseload_pct": 60, "baseload_mw": round(peak_load * 0.60),
        "renewable_pct": 15, "renewable_mw": round(peak_load * 0.15),
        "peaker_pct": 20, "peaker_mw": round(peak_load * 0.20),
        "reserve_pct": 5, "reserve_mw": round(peak_load * 0.05),
    }
    
    # 6. Alerts
    alerts = []
    if overall_risk == "HIGH":
        alerts.append("High overload risk detected! Consider activating peaker plants and demand response programs.")
    if "MEDIUM" in risk_levels:
        alerts.append("Medium overload risk in upcoming hours. Prepare reserve capacity.")

    return {
        "hourly_forecast": hourly_forecast,
        "summary": {
            "total_demand_gwh": round(total_demand_gwh, 2),
            "peak_load_mw": round(peak_load, 2),
            "peak_hour": peak_hour_data['hour'],
            "peak_hours": peak_hours,
            "overall_risk": overall_risk,
            "peak_hour_count": len(peak_hours)
        },
        "model_accuracy": model_accuracy,
        "weather": weather_data.reset_index().to_dict(orient='records'),
        "grid_allocation": grid_allocation,
        "alerts": alerts
    }

@app.get("/api/historical")
async def get_historical_data(hours: int = 168):
    """Retrieve the last N hours of actual load data."""
    try:
        df = pd.read_csv('data/load_history.csv', index_col='datetime', parse_dates=True)
        return df.tail(hours).reset_index().to_dict(orient='records')
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Historical data file not found.")

def run_training_task():
    """The background task for retraining models."""
    print("--- Background retraining task started ---")
    data_path = 'data/load_history.csv'
    models_dir = 'models'
    
    # Ensure data exists, if not, generate it
    if not os.path.exists(data_path):
        print("Data not found, generating new synthetic data...")
        generate_synthetic_data(data_path)
        
    train_models(data_path, models_dir)
    
    # Update app state after training
    app_state["models_loaded"] = True
    app_state["last_trained"] = time.ctime(os.path.getmtime(os.path.join(models_dir, 'arima_model.pkl')))
    print("--- Background retraining task finished ---")

@app.post("/api/retrain")
async def trigger_retraining(background_tasks: BackgroundTasks):
    """Triggers a full model retraining process in the background."""
    background_tasks.add_task(run_training_task)
    return {"message": "Model retraining started in the background. It may take several minutes. Check /api/health for status."}

if __name__ == "__main__":
    import uvicorn
    print("Starting Uvicorn server directly. Note: For production, use a Gunicorn/Uvicorn worker setup.")
    uvicorn.run(app, host="0.0.0.0", port=8000)
