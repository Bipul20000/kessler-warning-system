import requests
import pandas as pd
from datetime import datetime, timedelta

def fetch_nasa_asteroids():
    today = datetime.today()
    start_date = (today - timedelta(days=7)).strftime('%Y-%m-%d')
    end_date = today.strftime('%Y-%m-%d')
    
    url = f"https://api.nasa.gov/neo/rest/v1/feed?start_date={start_date}&end_date={end_date}&api_key=DEMO_KEY"
    response = requests.get(url)
    
    if response.status_code != 200:
        return pd.DataFrame()
        
    data = response.json()
    neo_dict = data.get('near_earth_objects', {})
    
    parsed_data = []
    for date_key, asteroids in neo_dict.items():
        for ast in asteroids:
            parsed_data.append({
                "Hazard_Name": ast.get('name'),
                "Estimated_Diameter_Min_m": ast['estimated_diameter']['meters']['estimated_diameter_min'],
                "Estimated_Diameter_Max_m": ast['estimated_diameter']['meters']['estimated_diameter_max'],
                "Is_Potentially_Hazardous": ast.get('is_potentially_hazardous_asteroid'),
                "Close_Approach_Date": ast['close_approach_data'][0]['close_approach_date_full'],
                "Relative_Velocity_kmh": ast['close_approach_data'][0]['relative_velocity']['kilometers_per_hour'],
                "Miss_Distance_km": ast['close_approach_data'][0]['miss_distance']['kilometers']
            })
        
    return pd.DataFrame(parsed_data)

def fetch_noaa_space_weather():
    url = "https://services.swpc.noaa.gov/json/goes/primary/xrays-7-day.json"
    response = requests.get(url)
    
    if response.status_code != 200:
        return pd.DataFrame()
        
    data = response.json()
    
    parsed_data = []
    for reading in data:
        parsed_data.append({
            "Timestamp": reading.get('time_tag'),
            "X_Ray_Flux": reading.get('flux'),
            "Energy_Band": reading.get('energy')
        })
        
    return pd.DataFrame(parsed_data)

if __name__ == "__main__":
    print("Extracting NASA Asteroid Data (7-Day Max Window)...")
    df_asteroids = fetch_nasa_asteroids()
    df_asteroids.to_csv("nasa_asteroids_raw.csv", index=False)
    print(f"Asteroids retrieved: {len(df_asteroids)}")
    
    print("Extracting NOAA Space Weather Data (7-Day Full Feed)...")
    df_weather = fetch_noaa_space_weather()
    df_weather.to_csv("noaa_weather_raw.csv", index=False)
    print(f"Weather readings retrieved: {len(df_weather)}")