"""
Weather Service
Integrates with OpenWeatherMap API for real-time weather data
Includes caching and farming-specific weather tips
"""
import os
import json
import time
import requests
from datetime import datetime, timedelta
from utils.helpers import get_weather_tip


class WeatherService:
    """Weather data service with caching and farming tips"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('WEATHER_API_KEY', '')
        self.base_url = 'http://api.openweathermap.org/data/2.5'
        self.cache = {}  # In-memory cache
        self.cache_duration = 30 * 60  # 30 minutes in seconds
    
    def get_current_weather(self, city, language='hi'):
        """
        Get current weather for a city with farming tips
        
        Args:
            city: city name (e.g., 'Nashik', 'Pune')
            language: 'hi' or 'en'
        
        Returns:
            dict with weather data and farming recommendations
        """
        # Check cache first
        cache_key = f"current_{city}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        # If no API key, return demo data
        if not self.api_key or self.api_key.startswith('your_'):
            return self._get_demo_weather(city, language)
        
        try:
            lang_code = 'hi' if language == 'hi' else 'en'
            url = f"{self.base_url}/weather"
            params = {
                'q': f"{city},IN",
                'appid': self.api_key,
                'units': 'metric',
                'lang': lang_code
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            weather_data = {
                "status": "success",
                "city": city,
                "temperature": round(data["main"]["temp"], 1),
                "feels_like": round(data["main"]["feels_like"], 1),
                "humidity": data["main"]["humidity"],
                "pressure": data["main"]["pressure"],
                "description": data["weather"][0]["description"],
                "icon": data["weather"][0]["icon"],
                "wind_speed": round(data["wind"]["speed"] * 3.6, 1),  # m/s to km/h
                "rain_1h": data.get("rain", {}).get("1h", 0),
                "clouds": data.get("clouds", {}).get("all", 0),
                "sunrise": datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M"),
                "sunset": datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M"),
            }
            
            # Add farming tips
            weather_data["farming_tips"] = get_weather_tip(
                weather_data["temperature"],
                weather_data["humidity"],
                weather_data["wind_speed"],
                weather_data["rain_1h"],
                language
            )
            
            # Cache the result
            self._set_cache(cache_key, weather_data)
            
            return weather_data
        
        except requests.exceptions.Timeout:
            return {"status": "error", "error": "Server timeout. Please try again later."}
        except requests.exceptions.HTTPError as e:
            return {"status": "error", "error": f"Weather API error: {e.response.status_code}"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def get_forecast(self, city, language='hi'):
        """Get 5-day weather forecast"""
        cache_key = f"forecast_{city}"
        cached = self._get_cached(cache_key)
        if cached:
            return cached
        
        if not self.api_key or self.api_key.startswith('your_'):
            return self._get_demo_forecast(city, language)
        
        try:
            lang_code = 'hi' if language == 'hi' else 'en'
            url = f"{self.base_url}/forecast"
            params = {
                'q': f"{city},IN",
                'appid': self.api_key,
                'units': 'metric',
                'lang': lang_code,
                'cnt': 40  # 5 days * 8 (3-hour intervals)
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            daily_forecast = {}
            for item in data.get("list", []):
                date = item["dt_txt"].split(" ")[0]
                if date not in daily_forecast:
                    daily_forecast[date] = {
                        "date": date,
                        "temp_min": item["main"]["temp_min"],
                        "temp_max": item["main"]["temp_max"],
                        "humidity": item["main"]["humidity"],
                        "description": item["weather"][0]["description"],
                        "icon": item["weather"][0]["icon"],
                        "rain": item.get("rain", {}).get("3h", 0)
                    }
                else:
                    daily_forecast[date]["temp_min"] = min(
                        daily_forecast[date]["temp_min"], item["main"]["temp_min"])
                    daily_forecast[date]["temp_max"] = max(
                        daily_forecast[date]["temp_max"], item["main"]["temp_max"])
                    daily_forecast[date]["rain"] += item.get("rain", {}).get("3h", 0)
            
            forecast_data = {
                "status": "success",
                "city": city,
                "forecast": list(daily_forecast.values())[:5]
            }
            
            self._set_cache(cache_key, forecast_data)
            return forecast_data
        
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def _get_demo_weather(self, city, language='hi'):
        """Demo weather data when API key is not configured"""
        import random
        temp = round(random.uniform(22, 35), 1)
        humidity = random.randint(40, 85)
        wind = round(random.uniform(5, 25), 1)
        rain = round(random.uniform(0, 5), 1) if random.random() > 0.5 else 0
        
        descriptions = {
            'hi': ['साफ आसमान', 'कुछ बादल', 'छितरे बादल', 'हल्की बारिश', 'धुंधला'],
            'en': ['Clear sky', 'Few clouds', 'Scattered clouds', 'Light rain', 'Haze']
        }
        desc = random.choice(descriptions.get(language, descriptions['en']))
        
        weather_data = {
            "status": "success",
            "city": city,
            "temperature": temp,
            "feels_like": temp + random.uniform(-2, 2),
            "humidity": humidity,
            "pressure": random.randint(1005, 1020),
            "description": desc,
            "icon": "02d",
            "wind_speed": wind,
            "rain_1h": rain,
            "clouds": random.randint(10, 80),
            "sunrise": "06:15",
            "sunset": "18:45",
            "demo_mode": True,
            "farming_tips": get_weather_tip(temp, humidity, wind, rain, language)
        }
        
        return weather_data
    
    def _get_demo_forecast(self, city, language='hi'):
        """Demo forecast data"""
        import random
        forecast = []
        base_date = datetime.now()
        
        for i in range(5):
            date = (base_date + timedelta(days=i)).strftime("%Y-%m-%d")
            forecast.append({
                "date": date,
                "temp_min": round(random.uniform(18, 25), 1),
                "temp_max": round(random.uniform(28, 38), 1),
                "humidity": random.randint(40, 80),
                "description": random.choice(['Clear', 'Partly cloudy', 'Cloudy', 'Light rain']),
                "icon": "02d",
                "rain": round(random.uniform(0, 10), 1) if random.random() > 0.6 else 0
            })
        
        return {
            "status": "success",
            "city": city,
            "forecast": forecast,
            "demo_mode": True
        }
    
    def _get_cached(self, key):
        """Get data from cache if still valid"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if time.time() - timestamp < self.cache_duration:
                data["cached"] = True
                return data
        return None
    
    def _set_cache(self, key, data):
        """Store data in cache"""
        self.cache[key] = (data, time.time())
