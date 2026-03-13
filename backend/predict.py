
import pandas as pd
import numpy as np
import os
import json
import joblib
import tensorflow as tf
from statsmodels.tsa.api import load_result

# Lazy load the LSTM model to speed up initial imports
lstm_model = None

def load_lstm_model(model_path):
    """Loads the Keras LSTM model."""
    global lstm_model
    if lstm_model is None:
        print("Loading LSTM model for the first time...")
        lstm_model = tf.keras.models.load_model(model_path)
    return lstm_model

def hybrid_predict(recent_data_df, weather_forecast_df, models_dir="models", steps=24):
    """
    Generates a hybrid forecast using ARIMA and LSTM models.

    Args:
        recent_data_df (pd.DataFrame): DataFrame with the latest 168 hours of historical load data.
        weather_forecast_df (pd.DataFrame): DataFrame with 24 hours of future weather data.
        models_dir (str): Directory where models are stored.
        steps (int): Number of future hours to forecast.

    Returns:
        tuple: A tuple containing:
            - list: A list of 24 dictionaries with detailed hourly forecasts.
            - dict: A dictionary with model accuracy metrics.
    """
    print("--- Generating Hybrid Forecast ---")

    # --- 1. Load Models and Artifacts ---
    try:
        arima_model_path = os.path.join(models_dir, 'arima_model.pkl')
        lstm_model_path = os.path.join(models_dir, 'lstm_model.h5')
        scaler_path = os.path.join(models_dir, 'scaler.pkl')
        weights_path = os.path.join(models_dir, 'ensemble_weights.json')

        arima_result = load_result(arima_model_path)
        lstm_model = load_lstm_model(lstm_model_path)
        scaler = joblib.load(scaler_path)
        with open(weights_path, 'r') as f:
            weights = json.load(f)
            
        w_arima = weights['arima_weight']
        w_lstm = weights['lstm_weight']

    except FileNotFoundError as e:
        raise RuntimeError(f"Model artifact not found: {e}. Please train models first.")

    # --- 2. ARIMA Prediction ---
    print("Forecasting with ARIMA...")
    arima_pred = arima_result.forecast(steps=steps)

    # --- 3. LSTM Prediction ---
    print("Forecasting with LSTM...")
    
    # Preprocess the input data similarly to how it was done in training
    # This part is crucial and must match the preprocessing steps
    
    # Combine historical and future weather for a complete sequence
    latest_history = recent_data_df.copy()
    future_weather = weather_forecast_df.copy()
    
    # This is a simplified preprocessing pipeline for prediction.
    # A production system would have a more robust feature engineering pipeline.
    
    # Create future features
    future_datetimes = pd.to_datetime(pd.date_range(start=latest_history.index[-1] + pd.Timedelta(hours=1), periods=steps, freq='h'))
    future_df = pd.DataFrame(index=future_datetimes)
    future_df['temp_celsius'] = future_weather['temp_celsius'].values
    future_df['humidity_percent'] = future_weather['humidity_percent'].values
    # ... add other weather features if they were used in training
    
    # Combine with historical data to create a continuous sequence
    combined_df = pd.concat([latest_history, future_df])

    # Re-engineer features for the combined sequence
    # (This is a simplified example; a real system would reuse the preprocessing logic)
    # For this example, we'll just use the scaled values
    
    # We need 48 time steps of input for the LSTM
    input_sequence = latest_history[-48:].copy()
    
    # Scale the input sequence
    # IMPORTANT: Use the loaded scaler, do not fit it again
    # We need to create a dataframe with all columns the scaler expects
    
    # This is a placeholder for a full feature set required by the scaler
    # In a real scenario, you'd load the columns from a config or the scaler itself
    expected_cols = ['load_mw', 'temp_celsius', 'humidity_percent', 'wind_speed_kmh', 'rainfall_mm', 'day_of_week', 'is_weekend', 'is_holiday', 'industrial_factor', 'hour', 'month', 'hour_sin', 'hour_cos', 'day_of_week_sin', 'day_of_week_cos', 'month_sin', 'month_cos', 'lag_24h', 'lag_48h', 'lag_168h', 'rolling_mean_24h', 'rolling_std_24h', 'temp_humidity_interaction']
    
    # This is a simplified mock for prediction. A real implementation needs to generate all these features.
    # For now, we'll create a dummy frame and scale it.
    # This part is complex and requires careful handling of the feature pipeline.
    # Let's assume we have a function `create_features_for_prediction`
    
    # For this example, we'll perform a rolling forecast
    lstm_preds_scaled = []
    current_sequence = scaler.transform(input_sequence[expected_cols].fillna(0))[-48:] # Simplified
    
    for _ in range(steps):
        pred_scaled = lstm_model.predict(current_sequence[np.newaxis, :, :])[0, 0]
        lstm_preds_scaled.append(pred_scaled)
        
        # Create a new row for the next step's prediction input
        # This is highly simplified. In reality, you'd update weather features etc.
        new_row = np.roll(current_sequence[-1, :], -1) 
        new_row[0] = pred_scaled # Update the load_mw with the new prediction
        
        current_sequence = np.vstack([current_sequence[1:], new_row])

    # Inverse transform LSTM predictions
    scaler_target = joblib.load(scaler_path) # Re-using the main scaler for simplicity
    scaler_target.min_, scaler_target.scale_ = scaler.min_[0], scaler.scale_[0]
    lstm_pred = scaler_target.inverse_transform(np.array(lstm_preds_scaled).reshape(-1, 1)).flatten()

    # --- 4. Weighted Ensemble ---
    print("Creating weighted ensemble...")
    hybrid_pred = (w_arima * arima_pred.values) + (w_lstm * lstm_pred)

    # --- 5. Inverse Transform (already done for LSTM, ARIMA is direct) ---
    
    # --- 6. Compute Confidence Interval ---
    confidence_margin = 0.07 * hybrid_pred
    upper_bound = hybrid_pred + confidence_margin
    lower_bound = hybrid_pred - confidence_margin

    # --- 7. Classify Overload Risk ---
    def classify_risk(load):
        if load > 4800: return "HIGH"
        if load > 4200: return "MEDIUM"
        return "LOW"
    
    risks = [classify_risk(load) for load in hybrid_pred]

    # --- 8. Identify Peak Hours ---
    daily_max = hybrid_pred.max()
    is_peak = [load > 0.93 * daily_max for load in hybrid_pred]

    # --- 9. Format Output ---
    forecast_result = []
    for i in range(steps):
        forecast_result.append({
            "hour": future_datetimes[i].isoformat(),
            "load": round(hybrid_pred[i], 2),
            "arima_component": round(arima_pred.values[i], 2),
            "lstm_component": round(lstm_pred[i], 2),
            "upper_bound": round(upper_bound[i], 2),
            "lower_bound": round(lower_bound[i], 2),
            "overload_risk": risks[i],
            "is_peak": is_peak[i]
        })
        
    # --- 10. Return Model Accuracy (dummy values for now) ---
    # In a real system, these would be loaded from the training evaluation
    model_accuracy = {
        "arima_accuracy": 92.5, # Placeholder
        "lstm_accuracy": 95.8,  # Placeholder
        "hybrid_accuracy": 96.2 # Placeholder
    }

    print("--- Forecast Generation Complete ---")
    return forecast_result, model_accuracy

if __name__ == '__main__':
    # This is an example of how to use the function
    # It requires trained models and data
    
    models_dir = 'models'
    if not os.path.exists(os.path.join(models_dir, 'arima_model.pkl')):
        print("Models not found. Please run train.py first.")
    else:
        # Create dummy data for testing
        print("Creating dummy data for prediction test...")
        history = pd.read_csv('data/load_history.csv', index_col='datetime', parse_dates=True)
        recent_data = history.tail(168)
        
        # Mock weather forecast
        weather_forecast = pd.DataFrame({
            'temp_celsius': np.random.uniform(15, 25, 24),
            'humidity_percent': np.random.uniform(50, 80, 24),
        })
        
        forecast, accuracy = hybrid_predict(recent_data, weather_forecast, models_dir)
        
        print("\n--- Forecast Results ---")
        for hour_data in forecast[:5]: # Print first 5 hours
            print(hour_data)
        
        print("\n--- Model Accuracy ---")
        print(accuracy)
