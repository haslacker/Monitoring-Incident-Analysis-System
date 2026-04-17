import os
import requests

def get_api_key():
    return os.getenv("OPENWEATHER_API_KEY")


def get_weather(city, mode="prod"):

    if mode == "demo":
        return {
            "type": "weather",
            "city": city,
            "status": "ERROR",
            "error": "Simulated weather API failure (demo mode)"
        }
    
    api_key = get_api_key()

    if not api_key:
        return {
            "type": "weather",
            "city": city,
            "status": "ERROR",
            "error": "API key is missing"
        }

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "imperial"
    }

    response = requests.get(url, params=params, timeout=5)
    data = response.json()

    if response.status_code != 200 or "main" not in data:
        return {
            "type": "weather",
            "city": city,
            "status": "ERROR",
            "error": data.get("message", "Unknown error")
        }

    return {
        "type": "weather",
        "city": city,
        "status": "OK",
        "temp": data["main"]["temp"],
        "condition": data["weather"][0]["description"]
    }