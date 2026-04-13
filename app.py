import streamlit as st
import duckdb
import os
import json
import streamlit.components.v1 as components

# 1. Force Fullscreen / Hide Default Streamlit UI
st.set_page_config(page_title="ISRO SSA", layout="wide")
st.markdown("""
    <style>
        .block-container {padding: 0rem !important; max-width: 100% !important;}
        header {display: none !important;}
        footer {display: none !important;}
    </style>
""", unsafe_allow_html=True)

# 2. Connect to the Cloud
md_token = os.environ.get("MOTHERDUCK_TOKEN")
if md_token is None:
    try:
        md_token = st.secrets["MOTHERDUCK_TOKEN"]
    except:
        st.error("Database connection failed. Check tokens.")
        st.stop()

@st.cache_resource
def get_connection():
    return duckdb.connect(f'md:?motherduck_token={md_token}', config={'memory_limit': '500MB'})

con = get_connection()

# 3. Fetch Live Data and Format for the JavaScript
try:
    # Get Collisions
    df_col = con.execute("SELECT Target_Sat, Threat_Sat, Distance_km FROM fact_collision_risks ORDER BY Distance_km ASC LIMIT 10").df()
    conj_list = []
    for _, row in df_col.iterrows():
        dist = row['Distance_km']
        risk = 'critical' if dist < 10 else ('caution' if dist < 30 else 'safe')
        conj_list.append({'t': row['Target_Sat'], 's': row['Threat_Sat'], 'dist': dist, 'risk': risk})
    conj_json = json.dumps(conj_list)

    # Get Asteroids
    df_ast = con.execute("SELECT Hazard_Name, Miss_Distance_km, Is_Potentially_Hazardous FROM dim_asteroids ORDER BY Miss_Distance_km ASC LIMIT 10").df()
    ast_list = []
    for _, row in df_ast.iterrows():
        ast_list.append({'name': row['Hazard_Name'], 'dist': row['Miss_Distance_km'], 'hazard': bool(row['Is_Potentially_Hazardous'])})
    ast_json = json.dumps(ast_list)

    # Get Weather
    df_wx = con.execute("SELECT X_Ray_Flux FROM fact_space_weather ORDER BY Timestamp DESC LIMIT 10").df()
    flux_list = df_wx['X_Ray_Flux'].tolist()
    flux_list.reverse() # Order chronologically for the chart
    flux_json = json.dumps(flux_list)

except Exception as e:
    st.error(f"Data Pipeline Error: {e}")
    st.stop()

# 4. Inject Data into HTML and Render
with open("isro_theme.html", "r", encoding="utf-8") as file:
    html_template = file.read()

# Replace the placeholders with our live JSON strings
live_html = html_template.replace("__CONJ_DATA__", conj_json)
live_html = live_html.replace("__ASTEROIDS_DATA__", ast_json)
live_html = live_html.replace("__FLUX_DATA__", flux_json)

# Render the massive custom UI
components.html(live_html, height=1200, scrolling=True)