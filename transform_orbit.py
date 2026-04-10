import pandas as pd
from skyfield.api import load, EarthSatellite
import duckdb
import os
import numpy as np

def calculate_positions():
    df = pd.read_csv("active_satellites_raw.csv")
    
    ts = load.timescale()
    t = ts.now()
    
    x_coords = []
    y_coords = []
    z_coords = []
    valid_indices = []

    for index, row in df.iterrows():
        try:
            sat = EarthSatellite(row['Raw_Line_1'], row['Raw_Line_2'], row['Satellite_Name'], ts)
            geocentric = sat.at(t)
            pos = geocentric.position.km
            
            if np.isnan(pos[0]):
                raise ValueError("Math domain error")
                
            x_coords.append(pos[0])
            y_coords.append(pos[1])
            z_coords.append(pos[2])
            valid_indices.append(index)
        except Exception:
            pass

    df_valid = df.iloc[valid_indices].copy()
    df_valid['X_km'] = x_coords
    df_valid['Y_km'] = y_coords
    df_valid['Z_km'] = z_coords
    
    return df_valid

def push_and_analyze(df_xyz):
    df_asteroids = pd.read_csv("nasa_asteroids_raw.csv")
    df_weather = pd.read_csv("noaa_weather_raw.csv")

    md_token = os.environ.get("MOTHERDUCK_TOKEN")
    con = duckdb.connect(f'md:?motherduck_token={md_token}')
    
    con.execute("CREATE OR REPLACE TABLE dim_satellites AS SELECT * FROM df_xyz")
    con.execute("CREATE OR REPLACE TABLE dim_asteroids AS SELECT * FROM df_asteroids")
    con.execute("CREATE OR REPLACE TABLE fact_space_weather AS SELECT * FROM df_weather")
    
    risk_query = """
    CREATE OR REPLACE TABLE fact_collision_risks AS
    SELECT 
        a.Satellite_Name AS Target_Sat,
        b.Satellite_Name AS Threat_Sat,
        sqrt(pow(a.X_km - b.X_km, 2) + pow(a.Y_km - b.Y_km, 2) + pow(a.Z_km - b.Z_km, 2)) AS Distance_km
    FROM dim_satellites a
    JOIN dim_satellites b ON a.Satellite_Number != b.Satellite_Number
    WHERE Distance_km < 50
    ORDER BY Distance_km ASC
    """
    
    print("Executing 225+ million orbital distance calculations in MotherDuck...")
    con.execute(risk_query)
    
    print("Successfully loaded Satellites, Asteroids, and Space Weather into MotherDuck.")

if __name__ == "__main__":
    print("Converting TLEs to Cartesian Coordinates (This takes a few seconds)...")
    df_processed = calculate_positions()
    push_and_analyze(df_processed)