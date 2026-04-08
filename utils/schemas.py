"""
Data Schemas for A2A Communication

Pydantic models that define the structured data exchanged between agents.
These schemas ensure type safety and validation in agent-to-agent communication.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import date


class DayForecast(BaseModel):
    """Single day weather forecast with key metrics"""
    
    date: str = Field(..., description="Date in YYYY-MM-DD format")
    
    temperature_high: float = Field(
        ..., 
        description="High temperature in Celsius"
    )
    
    temperature_low: float = Field(
        ..., 
        description="Low temperature in Celsius"
    )
    
    condition: str = Field(
        ..., 
        description="Weather condition (e.g., 'Sunny', 'Rainy', 'Cloudy')"
    )
    
    precipitation_chance: float = Field(
        ..., 
        ge=0, 
        le=100, 
        description="Chance of precipitation in percentage"
    )
    
    precipitation_mm: Optional[float] = Field(
        None,
        description="Expected precipitation in millimeters"
    )
    
    wind_speed: float = Field(
        ..., 
        description="Wind speed in km/h"
    )
    
    humidity: Optional[int] = Field(
        None,
        ge=0,
        le=100,
        description="Humidity percentage"
    )


class WeatherIntelligence(BaseModel):
    """
    Structured output from Weather Intelligence Agent.
    
    This is the formal A2A contract between the LangGraph weather agent
    and the CrewAI planning crew. It represents interpreted weather data,
    not just raw API responses.
    """
    
    destination: str = Field(..., description="Destination city")
    
    days: List[DayForecast] = Field(
        ..., 
        description="Day-by-day weather forecasts"
    )
    
    recommendations: List[str] = Field(
        ..., 
        description="Weather-based activity recommendations",
        json_schema_extra={
            "examples": [
                "Day 2: Heavy rain expected - prefer indoor attractions like museums",
                "Day 3: Perfect weather for outdoor sightseeing"
            ]
        }
    )
    
    timing_advice: Dict[str, str] = Field(
        ...,
        description="Best timing for different activity types",
        json_schema_extra={
            "example": {
                "outdoor_activities": "morning (8am-11am)",
                "sightseeing": "afternoon (2pm-6pm)",
                "dining": "evening (7pm-10pm)"
            }
        }
    )
    
    overall_suitability: str = Field(
        ...,
        description="Overall trip weather assessment",
        pattern="^(excellent|good|fair|challenging)$"
    )
    
    weather_alerts: List[str] = Field(
        default_factory=list,
        description="Important weather warnings or alerts"
    )


class TripItinerary(BaseModel):
    """Output structure from planning crew"""
    
    destination: str
    total_days: int
    daily_plans: List[Dict[str, Any]]
    total_estimated_cost: float
    budget_breakdown: Dict[str, float]
    weather_adaptations: List[str]
    tips: List[str]
