
import pandas as pd
import numpy as np
import os
import json
import joblib
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_squared_error, mean_absolute_error
from sklearn.preprocessing import MinMaxScaler
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

from preprocess import preprocess_data
from data.generate_synthetic_data import generate_synthetic_data

def mean_absolute_percentage_error(y_true, y_pred): 
    """Calculates MAPE."""
    y_true, y_pred = np.array(y_true), np.array(y_pred)
    return np.mean(np.abs((y_true - y_pred) / y_true)) * 100

def train_models(data_path, models_dir="models"):
    """
    Trains ARIMA and LSTM models, evaluates them, and saves them.

    Args:
        data_path (str): Path to the raw data CSV.
        models_dir (str): Directory to save trained models and artifacts.
    """
    print("--- Starting Model Training ---")
    
    # --- 1. Data Preparation ---
    scaler_path = os.path.join(models_dir, 'scaler.pkl')
    X_train, y_train, X_val, y_val, X_test, y_test, scaler = preprocess_data(
        data_path, scaler_path=scaler_path
    )
    
    # For inverse scaling later
    scaler_target = MinMaxScaler()
    scaler_target.min_, scaler_target.scale_ = scaler.min_[0], scaler.scale_[0]

    # Get unscaled data for ARIMA
    full_df = pd.read_csv(data_path, index_col='datetime', parse_dates=True)
    train_size = len(X_train) + len(X_val)
    train_df = full_df.iloc[:train_size]

    # --- 2. ARIMA Model ---
    print("\n--- Training ARIMA Model ---")
    try:
        arima_model = ARIMA(train_df['load_mw'], order=(5, 1, 2), seasonal_order=(1, 1, 1, 24))
        arima_result = arima_model.fit()
        
        # Evaluate ARIMA
        test_df = full_df.iloc[train_size:]
        arima_preds = arima_result.forecast(steps=len(test_df))
        
        arima_rmse = np.sqrt(mean_squared_error(test_df['load_mw'], arima_preds))
        arima_mae = mean_absolute_error(test_df['load_mw'], arima_preds)
        arima_mape = mean_absolute_percentage_error(test_df['load_mw'], arima_preds)
        
        print(f"ARIMA AIC: {arima_result.aic:.2f}, RMSE: {arima_rmse:.2f}, MAE: {arima_mae:.2f}, MAPE: {arima_mape:.2f}%")
        
        # Save ARIMA model
        arima_path = os.path.join(models_dir, 'arima_model.pkl')
        arima_result.save(arima_path)
        print(f"ARIMA model saved to {arima_path}")

    except Exception as e:
        print(f"Error training ARIMA model: {e}")
        arima_rmse = float('inf') # Assign a high RMSE if it fails

    # --- 3. LSTM Model ---
    print("\n--- Training LSTM Model ---")
    try:
        n_features = X_train.shape[2]
        
        lstm_model = Sequential([
            LSTM(128, return_sequences=True, input_shape=(X_train.shape[1], n_features)),
            Dropout(0.2),
            LSTM(64, return_sequences=False),
            Dropout(0.2),
            Dense(32, activation='relu'),
            Dense(1)
        ])
        
        lstm_model.compile(optimizer='adam', loss='huber')
        
        early_stopping = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True)
        reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5)
        
        history = lstm_model.fit(
            X_train, y_train,
            epochs=100,
            batch_size=32,
            validation_data=(X_val, y_val),
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Evaluate LSTM
        lstm_preds_scaled = lstm_model.predict(X_test)
        y_test_unscaled = scaler_target.inverse_transform(y_test.reshape(-1, 1))
        lstm_preds_unscaled = scaler_target.inverse_transform(lstm_preds_scaled)
        
        lstm_rmse = np.sqrt(mean_squared_error(y_test_unscaled, lstm_preds_unscaled))
        lstm_mae = mean_absolute_error(y_test_unscaled, lstm_preds_unscaled)
        lstm_mape = mean_absolute_percentage_error(y_test_unscaled, lstm_preds_unscaled)
        
        print(f"LSTM Test RMSE: {lstm_rmse:.2f}, MAE: {lstm_mae:.2f}, MAPE: {lstm_mape:.2f}%")
        
        # Save LSTM model
        lstm_path = os.path.join(models_dir, 'lstm_model.h5')
        lstm_model.save(lstm_path)
        print(f"LSTM model saved to {lstm_path}")

    except Exception as e:
        print(f"Error training LSTM model: {e}")
        lstm_rmse = float('inf')

    # --- 4. Ensemble Weights ---
    print("\n--- Calculating Ensemble Weights ---")
    if arima_rmse != float('inf') and lstm_rmse != float('inf'):
        total_rmse = arima_rmse + lstm_rmse
        arima_weight = lstm_rmse / total_rmse
        lstm_weight = arima_rmse / total_rmse
        
        weights = {'arima_weight': arima_weight, 'lstm_weight': lstm_weight}
        weights_path = os.path.join(models_dir, 'ensemble_weights.json')
        
        with open(weights_path, 'w') as f:
            json.dump(weights, f)
            
        print(f"Ensemble weights calculated and saved to {weights_path}:")
        print(f"  - ARIMA Weight: {arima_weight:.4f}")
        print(f"  - LSTM Weight:  {lstm_weight:.4f}")
    else:
        print("Could not calculate ensemble weights due to model training failure.")

    print("\n--- Model Training Complete ---")


if __name__ == '__main__':
    current_dir = os.path.dirname(__file__)
    data_file = os.path.join(current_dir, 'data', 'load_history.csv')
    models_dir = os.path.join(current_dir, 'models')

    # Ensure data exists
    if not os.path.exists(data_file):
        print("load_history.csv not found. Running data generation script...")
        generate_synthetic_data(data_file)
    
    # Create models directory if it doesn't exist
    os.makedirs(models_dir, exist_ok=True)
    
    train_models(data_file, models_dir)
