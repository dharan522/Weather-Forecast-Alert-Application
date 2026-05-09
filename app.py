
import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

st.set_page_config(
    page_title="Weather Forecast & Alert App",
    page_icon="🌦️",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #0f172a;
    color: white;
}
.stButton>button {
    border-radius: 10px;
    background-color: #2563eb;
    color: white;
    height: 3em;
    width: 100%;
}
.metric-card {
    background: #1e293b;
    padding: 20px;
    border-radius: 15px;
}
</style>
""", unsafe_allow_html=True)

st.title("🌦️ Weather Forecast & Alert Dashboard")
st.write("Advanced Python Weather Monitoring Application")

mode = st.sidebar.selectbox(
    "Select Mode",
    ["Simulation Mode", "Live API Mode"]
)

city = st.sidebar.text_input("Enter City Name", "Chennai")

TEMP_THRESHOLD = st.sidebar.slider("Temperature Alert", 20, 50, 35)
HUMIDITY_THRESHOLD = st.sidebar.slider("Humidity Alert", 40, 100, 80)

def simulation_data():
    return {
        "name": "Chennai",
        "main": {
            "temp": 39,
            "humidity": 85
        },
        "weather": [
            {
                "main": "Rain",
                "description": "heavy rain"
            }
        ]
    }

def fetch_weather(city):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(BASE_URL, params=params)
    response.raise_for_status()
    return response.json()

def generate_alerts(temp, humidity, desc):
    alerts = []

    if temp > TEMP_THRESHOLD:
        alerts.append("⚠️ High Temperature Alert")

    if humidity > HUMIDITY_THRESHOLD:
        alerts.append("⚠️ High Humidity Alert")

    if "rain" in desc.lower():
        alerts.append("🌧️ Rain Alert")

    if "storm" in desc.lower():
        alerts.append("⛈️ Storm Alert")

    return alerts

if st.button("Fetch Weather Data"):

    try:
        if mode == "Simulation Mode":
            data = simulation_data()
        else:
            data = fetch_weather(city)

        city_name = data["name"]
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        condition = data["weather"][0]["main"]
        description = data["weather"][0]["description"]

        alerts = generate_alerts(temp, humidity, description)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("🌡 Temperature", f"{temp} °C")

        with col2:
            st.metric("💧 Humidity", f"{humidity}%")

        with col3:
            st.metric("☁ Condition", condition)

        st.subheader("📋 Weather Summary")

        st.write(f"City: {city_name}")
        st.write(f"Description: {description}")
        st.write(f"Timestamp: {datetime.now()}")

        st.subheader("🚨 Alerts")

        if alerts:
            for alert in alerts:
                st.error(alert)
        else:
            st.success("No alerts detected")

        report = pd.DataFrame({
            "City": [city_name],
            "Temperature": [temp],
            "Humidity": [humidity],
            "Condition": [condition],
            "Description": [description],
            "Timestamp": [datetime.now()]
        })

        os.makedirs("reports", exist_ok=True)
        report.to_csv("reports/weather_report.csv", index=False)

        st.subheader("📊 Weather Visualization")

        fig, ax = plt.subplots(figsize=(6,4))
        ax.bar(["Temperature", "Humidity"], [temp, humidity])

        st.pyplot(fig)

        st.subheader("📁 Generated Report")
        st.dataframe(report)

    except Exception as e:
        st.error(f"Error: {e}")
