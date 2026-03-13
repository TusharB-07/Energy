
import pandas as pd
import numpy as np
import holidays

def generate_synthetic_data(output_path="load_history.csv"):
    """
    Generates a realistic hourly electricity load dataset for 2 years.

    Args:
        output_path (str): The path to save the generated CSV file.
    """
    print("Generating synthetic energy consumption data...")
    
    # Create a datetime range for 2 years
    start_date = "2022-01-01 00:00:00"
    end_date = "2023-12-31 23:00:00"
    datetimes = pd.to_datetime(pd.date_range(start=start_date, end=end_date, freq='h'))
    
    df = pd.DataFrame({'datetime': datetimes})
    
    # --- Feature Engineering ---
    df['hour'] = df['datetime'].dt.hour
    df['day_of_week'] = df['datetime'].dt.dayofweek
    df['month'] = df['datetime'].dt.month
    df['year'] = df['datetime'].dt.year
    
    # Holiday feature
    us_holidays = holidays.US(years=[2022, 2023])
    df['is_holiday'] = df['datetime'].dt.date.astype('datetime64[ns]').isin(us_holidays)
    df['is_weekend'] = df['day_of_week'].isin([5, 6])

    # --- Weather Simulation ---
    # Seasonal temperature profile
    df['temp_celsius'] = 15 - 10 * np.cos(2 * np.pi * (df['datetime'].dt.dayofyear - 15) / 365.25)
    df['temp_celsius'] += np.random.normal(0, 2, len(df)) # Add daily noise
    
    # Humidity inversely related to temperature
    df['humidity_percent'] = 70 + 15 * np.cos(2 * np.pi * (df['datetime'].dt.dayofyear - 180) / 365.25)
    df['humidity_percent'] = np.clip(df['humidity_percent'] + np.random.normal(0, 5, len(df)), 30, 95)
    
    # Wind speed with some seasonality
    df['wind_speed_kmh'] = 15 - 10 * np.cos(2 * np.pi * (df['datetime'].dt.dayofyear - 60) / 365.25)
    df['wind_speed_kmh'] = np.clip(df['wind_speed_kmh'] + np.random.normal(0, 3, len(df)), 0, 50)
    
    # Rainfall (more in spring and fall)
    df['rainfall_mm'] = np.random.gamma(0.5, 0.1, len(df)) * (1 + np.sin(2 * np.pi * df['month'] / 12))
    df.loc[df['rainfall_mm'] < 0.1, 'rainfall_mm'] = 0

    # --- Load Simulation ---
    base_load = 4200
    
    # Daily profile
    daily_profile = 0.5 * (1 - np.cos(2 * np.pi * (df['hour'] - 5) / 24))**2
    daily_profile[df['hour'].between(17, 21)] *= 1.15 # Evening peak
    
    # Temperature effect
    temp_effect = (df['temp_celsius'] - 25).clip(lower=0) * 20 + \
                  (10 - df['temp_celsius']).clip(lower=0) * 15
                  
    # Weekend/Holiday effect
    weekend_holiday_effect = -0.20 * (df['is_weekend'] | df['is_holiday'])
    
    # Industrial factor (random spikes)
    industrial_factor = np.zeros(len(df))
    spike_indices = np.random.choice(df.index, size=int(0.005 * len(df)), replace=False)
    industrial_factor[spike_indices] = np.random.uniform(500, 1500, len(spike_indices))
    df['industrial_factor'] = industrial_factor
    
    # Combine components
    df['load_mw'] = base_load * (1 + daily_profile * 0.3) + temp_effect + df['industrial_factor']
    df['load_mw'] *= (1 + weekend_holiday_effect)
    
    # Add Gaussian noise
    noise = np.random.normal(0, 0.05 * df['load_mw'].mean(), len(df))
    df['load_mw'] += noise
    
    # Final adjustments
    df['load_mw'] = df['load_mw'].astype(int)
    df.set_index('datetime', inplace=True)
    
    final_cols = [
        'load_mw', 'temp_celsius', 'humidity_percent', 'wind_speed_kmh', 
        'rainfall_mm', 'day_of_week', 'is_weekend', 'is_holiday', 'industrial_factor'
    ]
    df = df[final_cols]
    
    # Save to CSV
    df.to_csv(output_path)
    print(f"Successfully generated and saved data to {output_path}")
    print("\nData preview:")
    print(df.head())
    print(f"\nData shape: {df.shape}")

if __name__ == "__main__":
    # Ensure the data directory exists
    import os
    data_dir = os.path.join(os.path.dirname(__file__))
    os.makedirs(data_dir, exist_ok=True)
    
    output_file_path = os.path.join(data_dir, "load_history.csv")
    generate_synthetic_data(output_file_path)
