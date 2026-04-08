"""
WeatherAPI.com Client

Free tier: 1 million calls/month
Sign up: https://www.weatherapi.com/signup.aspx
"""

import requests
from typing import List, Dict, Any
from datetime import datetime, timedelta


class WeatherAPIClient:
    """
    Client for WeatherAPI.com
    Provides free weather forecasting with generous limits.
    """
    
    BASE_URL = "http://api.weatherapi.com/v1"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def get_forecast(self, location: str, days: int = 3) -> Dict[str, Any]:
        """
        Get weather forecast for a location.
        
        Args:
            location: City name (e.g., "Paris" or "Paris, France")
            days: Number of days to forecast (1-10 for free tier)
        
        Returns:
            Forecast data including daily conditions
        """
        endpoint = f"{self.BASE_URL}/forecast.json"
        
        params = {
            "key": self.api_key,
            "q": location,
            "days": min(days, 10),  # Free tier max is 10 days
            "aqi": "no",  # Don't need air quality
            "alerts": "yes"  # Include weather alerts
        }
        
        try:
            response = requests.get(endpoint, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            raise Exception(f"Weather API error: {str(e)}")
    
    def parse_forecast_response(self, response: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Parse WeatherAPI response into simplified daily forecasts.
        
        Returns:
            List of daily forecast dictionaries
        """
        forecasts = []
        
        for day_data in response.get("forecast", {}).get("forecastday", []):
            forecast = {
                "date": day_data["date"],
                "temp_high": day_data["day"]["maxtemp_c"],
                "temp_low": day_data["day"]["mintemp_c"],
                "condition": day_data["day"]["condition"]["text"],
                "precipitation_chance": day_data["day"]["daily_chance_of_rain"],
                "precipitation_mm": day_data["day"]["totalprecip_mm"],
                "wind_speed": day_data["day"]["maxwind_kph"],
                "humidity": day_data["day"]["avghumidity"],
                "sunrise": day_data["astro"]["sunrise"],
                "sunset": day_data["astro"]["sunset"]
            }
            forecasts.append(forecast)
        
        return forecasts
    
    def get_alerts(self, response: Dict[str, Any]) -> List[str]:
        """Extract weather alerts from response"""
        alerts = []
        
        for alert in response.get("alerts", {}).get("alert", []):
            alerts.append(alert.get("headline", "Weather alert"))
        
        return alerts
