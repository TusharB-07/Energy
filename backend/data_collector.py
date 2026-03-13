
import os
import pandas as pd
import numpy as np
import requests
from datetime import datetime, timedelta

# Get API key from environment variable
API_KEY = os.getenv("OPENWEATHER_API_KEY")

def fetch_weather_forecast(city="New York"):
    """
    Fetches the 5-day/3-hour forecast from OpenWeatherMap and extracts the next 24 hours.
    
    Args:
        city (str): The city for which to fetch the weather forecast.

    Returns:
        pd.DataFrame: A DataFrame with the next 24 hours of weather data, or None if the API call fails.
    """
    if not API_KEY:
        print("⚠️ WARNING: OPENWEATHER_API_KEY not set. API call will be skipped.")
        return None

    print(f"Fetching live weather forecast for {city}...")
    URL = "http://api.openweathermap.org/data/2.5/forecast"
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric" # For Celsius
    }
    
    try:
        response = requests.get(URL, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        
        forecast_list = []
        
        # Extract the next 24 hours (8 * 3-hour intervals)
        for forecast in data['list'][:8]:
            forecast_list.append({
                'datetime': datetime.fromtimestamp(forecast['dt']),
                'temp_celsius': forecast['main']['temp'],
                'humidity_percent': forecast['main']['humidity'],
                'wind_speed_kmh': forecast['wind']['speed'] * 3.6, # Convert m/s to km/h
                'rain_mm': forecast.get('rain', {}).get('3h', 0) # Rain volume for the last 3 hours
            })
            
        df = pd.DataFrame(forecast_list).set_index('datetime')
        
        # Resample to hourly frequency and interpolate
        df_hourly = df.resample('h').interpolate(method='linear')
        
        print("Successfully fetched and processed weather data.")
        return df_hourly.head(24) # Return exactly 24 hours

    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: Could not fetch weather data from API: {e}")
        return None
    except Exception as e:
        print(f"❌ ERROR: An unexpected error occurred while processing weather data: {e}")
        return None

def get_mock_weather(condition="mild"):
    """
    Generates 24 hours of mock hourly weather data for a given condition.

    Args:
        condition (str): The weather scenario. One of ["hot_humid", "mild", "cold", "stormy", "heatwave"].

    Returns:
        pd.DataFrame: A DataFrame with 24 rows of mock weather data.
    """
    print(f"Generating mock weather data for condition: '{condition}'")
    
    now = datetime.now()
    datetimes = pd.to_datetime(pd.date_range(start=now, periods=24, freq='h'))
    
    base_params = {
        "hot_humid": {'temp': 28, 'humidity': 85, 'wind': 5, 'rain': 0.1},
        "mild":      {'temp': 18, 'humidity': 60, 'wind': 10, 'rain': 0},
        "cold":      {'temp': 5,  'humidity': 70, 'wind': 15, 'rain': 0.5},
        "stormy":    {'temp': 15, 'humidity': 90, 'wind': 40, 'rain': 5},
        "heatwave":  {'temp': 35, 'humidity': 75, 'wind': 8, 'rain': 0},
    }
    
    params = base_params.get(condition, base_params["mild"])
    
    # Create some realistic hourly variation
    hour_of_day = np.arange(24)
    temp_variation = -3 * np.cos(2 * np.pi * (hour_of_day - 4) / 24)
    
    temps = params['temp'] + temp_variation + np.random.normal(0, 0.5, 24)
    humidities = np.clip(params['humidity'] + np.random.normal(0, 5, 24), 20, 100)
    winds = np.clip(params['wind'] + np.random.normal(0, 5, 24), 0, 60)
    rains = np.clip(params['rain'] * np.random.rand(24) * 2, 0, 20)
    if condition != "stormy":
        rains[np.random.rand(24) > 0.2] = 0 # Make rain sporadic

    df = pd.DataFrame({
        'datetime': datetimes,
        'temp_celsius': temps,
        'humidity_percent': humidities,
        'wind_speed_kmh': winds,
        'rain_mm': rains
    }).set_index('datetime')
    
    return df

def get_weather_data(city="New York", mock_condition="mild"):
    """
    A wrapper function that tries to fetch real data first and falls back to mock data.
    """
    weather_data = fetch_weather_forecast(city)
    if weather_data is None:
        print("Falling back to mock weather data.")
        weather_data = get_mock_weather(mock_condition)
    return weather_data

if __name__ == '__main__':
    print("--- Testing Data Collector ---")
    
    # --- Test Case 1: API call (will be skipped if no key) ---
    print("\n1. Attempting to fetch live data...")
    live_data = get_weather_data(city="London")
    if live_data is not None:
        print("Live data received:")
        print(live_data.head())

    # --- Test Case 2: Mock data generation ---
    print("\n2. Generating mock 'heatwave' data...")
    mock_data = get_mock_weather("heatwave")
    print(mock_data.head())
    
    print("\n3. Generating mock 'stormy' data...")
    mock_data_stormy = get_mock_weather("stormy")
    print(mock_data_stormy.head())
