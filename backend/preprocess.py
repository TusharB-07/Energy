
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import joblib
import os

def cyclic_encode(data, col, max_val):
    """Encodes a cyclical feature."""
    data[col + '_sin'] = np.sin(2 * np.pi * data[col]/max_val)
    data[col + '_cos'] = np.cos(2 * np.pi * data[col]/max_val)
    return data

def preprocess_data(data_path, scaler_path="models/scaler.pkl", test_size=0.15, val_size=0.15, sequence_length=48):
    """
    Loads, preprocesses, and splits the energy load data.

    Args:
        data_path (str): Path to the load_history.csv file.
        scaler_path (str): Path to save the scaler object.
        test_size (float): Proportion of the dataset to allocate to the test split.
        val_size (float): Proportion of the dataset to allocate to the validation split.
        sequence_length (int): The number of time steps for each LSTM sample.

    Returns:
        tuple: A tuple containing:
            - X_train, y_train: Training data and labels.
            - X_val, y_val: Validation data and labels.
            - X_test, y_test: Test data and labels.
            - scaler: The fitted MinMaxScaler object.
    """
    print("Starting data preprocessing...")
    
    # 1. Load data
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found at {data_path}. Please generate it first.")
        
    df = pd.read_csv(data_path, index_col='datetime', parse_dates=True)
    
    # 2. Interpolate missing values
    df = df.interpolate(method='time')
    
    # 3. Remove outliers
    df = df[np.abs(df['load_mw'] - df['load_mw'].mean()) <= (3 * df['load_mw'].std())]
    
    # 4. Feature Engineering
    df['hour'] = df.index.hour
    df['day_of_week'] = df.index.dayofweek
    df['month'] = df.index.month
    
    # Cyclic features
    df = cyclic_encode(df, 'hour', 23)
    df = cyclic_encode(df, 'day_of_week', 6)
    df = cyclic_encode(df, 'month', 12)
    
    # Lag features
    for lag in [24, 48, 168]:
        df[f'lag_{lag}h'] = df['load_mw'].shift(lag)
        
    # Rolling window features
    df['rolling_mean_24h'] = df['load_mw'].shift(1).rolling(window=24).mean()
    df['rolling_std_24h'] = df['load_mw'].shift(1).rolling(window=24).std()
    
    # Interaction features
    df['temp_humidity_interaction'] = df['temp_celsius'] * df['humidity_percent'] / 100
    
    # Drop rows with NaNs created by lag/rolling features
    df.dropna(inplace=True)
    
    # 5. Apply MinMaxScaler
    scaler = MinMaxScaler()
    
    # We scale all columns, including the target 'load_mw' for the LSTM
    scaled_data = scaler.fit_transform(df)
    df_scaled = pd.DataFrame(scaled_data, index=df.index, columns=df.columns)
    
    # Save the scaler
    os.makedirs(os.path.dirname(scaler_path), exist_ok=True)
    joblib.dump(scaler, scaler_path)
    print(f"Scaler saved to {scaler_path}")

    # 6. Create sequences for LSTM
    X, y = [], []
    target_col_index = df.columns.get_loc('load_mw')
    
    for i in range(len(df_scaled) - sequence_length):
        X.append(df_scaled.iloc[i:i+sequence_length].values)
        y.append(df_scaled.iloc[i+sequence_length, target_col_index])
        
    X, y = np.array(X), np.array(y)
    
    print(f"Created sequences with shape X: {X.shape}, y: {y.shape}")

    # 7. Train/Validation/Test splits
    n_samples = len(X)
    n_test = int(n_samples * test_size)
    n_val = int(n_samples * val_size)
    n_train = n_samples - n_test - n_val
    
    X_train, y_train = X[:n_train], y[:n_train]
    X_val, y_val = X[n_train:n_train+n_val], y[n_train:n_train+n_val]
    X_test, y_test = X[n_train+n_val:], y[n_train+n_val:]
    
    print(f"Data split into: Train ({X_train.shape}), Validation ({X_val.shape}), Test ({X_test.shape})")
    
    return X_train, y_train, X_val, y_val, X_test, y_test, scaler

if __name__ == '__main__':
    # Example usage:
    # This assumes you are running this script from the `backend` directory
    # and the data is in `backend/data/load_history.csv`
    current_dir = os.path.dirname(__file__)
    data_file = os.path.join(current_dir, 'data', 'load_history.csv')
    models_dir = os.path.join(current_dir, 'models')
    scaler_file = os.path.join(models_dir, 'scaler.pkl')

    # First, ensure data exists
    if not os.path.exists(data_file):
        print("load_history.csv not found. Running data generation script...")
        from data.generate_synthetic_data import generate_synthetic_data
        generate_synthetic_data(data_file)
    
    # Now, preprocess the data
    preprocess_data(data_file, scaler_path=scaler_file)
    print("\nPreprocessing complete. You can now proceed to model training.")
