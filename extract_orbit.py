import requests
import pandas as pd

def fetch_celestrak_data():
    url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"
    response = requests.get(url)
    
    if response.status_code != 200:
        print("Failed to fetch data")
        return pd.DataFrame()

    raw_text = response.text.strip().split('\n')
    
    parsed_data = []
    
    for i in range(0, len(raw_text), 3):
        if i + 2 < len(raw_text):
            name = raw_text[i].strip()
            line1 = raw_text[i+1].strip()
            line2 = raw_text[i+2].strip()
            
            satellite_number = line1[2:7].strip()
            classification = line1[7:8].strip()
            designator = line1[9:17].strip()
            inclination = line2[8:16].strip()
            eccentricity = line2[26:33].strip()
            
            parsed_data.append({
                "Satellite_Name": name,
                "Satellite_Number": satellite_number,
                "Classification": classification,
                "International_Designator": designator,
                "Inclination": inclination,
                "Eccentricity": eccentricity,
                "Raw_Line_1": line1,
                "Raw_Line_2": line2
            })
            
    df = pd.DataFrame(parsed_data)
    return df

if __name__ == "__main__":
    print("Extracting orbital data...")
    df_satellites = fetch_celestrak_data()
    df_satellites.to_csv("active_satellites_raw.csv", index=False)
    print("Extraction complete. Records retrieved:")
    print(len(df_satellites))
    print(df_satellites.head())