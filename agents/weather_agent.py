"""
Weather Intelligence Agent

LangGraph-based agent that fetches weather data and interprets it using Gemini.
Implements BaseAgent interface with Agent Card for A2A communication.
"""

from typing import Dict, Any, TypedDict, List
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from agents.base_agent import BaseAgent
from utils.agent_cards import AgentCard, AgentCapability
from utils.schemas import WeatherIntelligence, DayForecast
from utils.weather_api import WeatherAPIClient


class WeatherState(TypedDict):
    """State definition for LangGraph workflow"""
    destination: str
    dates: List[str]
    num_days: int
    raw_weather: Dict[str, Any]
    parsed_forecasts: List[Dict[str, Any]]
    weather_alerts: List[str]
    intelligence: WeatherIntelligence


class WeatherIntelligenceAgent(BaseAgent):
    """
    LangGraph-based weather intelligence agent.
    
    Capabilities:
    - Fetches real-time weather data from WeatherAPI.com
    - Interprets weather patterns using Gemini LLM
    - Provides activity recommendations based on conditions
    - Suggests optimal timing for different activity types
    
    A2A Contract:
    - Input: destination (str), dates (list of date strings)
    - Output: WeatherIntelligence object with forecasts and recommendations
    """
    
    def __init__(self, weather_api_key: str, google_api_key: str):
        """
        Initialize weather intelligence agent.
        
        Args:
            weather_api_key: WeatherAPI.com API key
            google_api_key: Google Gemini API key
        """
        self.weather_client = WeatherAPIClient(weather_api_key)
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-lite-latest",  # Latest lite model
            google_api_key=google_api_key,
            temperature=0.3
        )
        self.graph = self._build_graph()
    
    def get_agent_card(self) -> AgentCard:
        """Declare agent capabilities via agent card"""
        return AgentCard(
            agent_id="weather-intelligence-agent",
            agent_name="Weather Intelligence Agent",
            version="1.0.0",
            capabilities=[AgentCapability.WEATHER_ANALYSIS],
            input_schema={
                "type": "object",
                "properties": {
                    "destination": {
                        "type": "string",
                        "description": "City name (e.g., 'Paris' or 'Paris, France')"
                    },
                    "dates": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 1,
                        "maxItems": 10,
                        "description": "List of dates in YYYY-MM-DD format"
                    }
                },
                "required": ["destination", "dates"]
            },
            output_schema=WeatherIntelligence.model_json_schema(),
            description="Fetches real-time weather data and interprets impact on travel activities using Gemini LLM reasoning",
            requires_api_keys=["GOOGLE_API_KEY", "WEATHERAPI_KEY"],
            status="active"
        )
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow for weather intelligence"""
        workflow = StateGraph(WeatherState)
        
        # Add nodes
        workflow.add_node("fetch_weather", self._fetch_weather)
        workflow.add_node("parse_weather", self._parse_weather)
        workflow.add_node("interpret_weather", self._interpret_weather)
        
        # Define flow
        workflow.set_entry_point("fetch_weather")
        workflow.add_edge("fetch_weather", "parse_weather")
        workflow.add_edge("parse_weather", "interpret_weather")
        workflow.add_edge("interpret_weather", END)
        
        return workflow.compile()
    
    def _fetch_weather(self, state: WeatherState) -> WeatherState:
        """Node 1: Fetch raw weather data from API"""
        print(f"  → Fetching weather for {state['destination']}...")
        
        raw_data = self.weather_client.get_forecast(
            location=state["destination"],
            days=state["num_days"]
        )
        
        state["raw_weather"] = raw_data
        return state
    
    def _parse_weather(self, state: WeatherState) -> WeatherState:
        """Node 2: Parse API response into structured format"""
        print(f"  → Parsing weather data...")
        
        forecasts = self.weather_client.parse_forecast_response(
            state["raw_weather"]
        )
        alerts = self.weather_client.get_alerts(state["raw_weather"])
        
        state["parsed_forecasts"] = forecasts
        state["weather_alerts"] = alerts
        return state
    
    def _interpret_weather(self, state: WeatherState) -> WeatherState:
        """Node 3: Use Gemini to interpret weather and provide intelligence"""
        print(f"  → Analyzing weather with Gemini...")
        
        # Build context for LLM
        weather_summary = self._build_weather_summary(state["parsed_forecasts"])
        
        # System prompt for weather intelligence
        system_prompt = """You are a weather intelligence expert for travel planning.
Analyze the weather forecast and provide intelligent recommendations for travelers.

Consider:
- Light rain (<2mm): Outdoor activities are OK with umbrella
- Moderate rain (2-5mm): Consider indoor alternatives
- Heavy rain (>5mm): Strongly prefer indoor activities
- Temperature extremes: Suggest timing adjustments (hot = morning/evening)
- Wind conditions: Impact on outdoor activities
- Multi-day patterns: Reorder activities if needed

Be specific, actionable, and concise."""

        user_prompt = f"""Destination: {state['destination']}

{weather_summary}

Provide:
1. Specific recommendations for each day (which activities suit the weather)
2. Timing advice for different activity types (outdoor, sightseeing, dining)
3. Overall trip suitability assessment (excellent/good/fair/challenging)
4. Any important weather warnings

Format as JSON matching this structure:
{{
    "recommendations": ["Day 1: ...", "Day 2: ...", ...],
    "timing_advice": {{"outdoor_activities": "...", "sightseeing": "...", "dining": "..."}},
    "overall_suitability": "excellent|good|fair|challenging"
}}"""

        # Get LLM response
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        # Parse LLM output
        import json
        try:
            # Handle different response formats
            content = response.content
            if isinstance(content, str):
                # Try to extract JSON from markdown code blocks if present
                if "```json" in content:
                    # Extract JSON from markdown code block
                    json_start = content.find("```json") + 7
                    json_end = content.find("```", json_start)
                    content = content[json_start:json_end].strip()
                elif "```" in content:
                    # Extract from generic code block
                    json_start = content.find("```") + 3
                    json_end = content.find("```", json_start)
                    content = content[json_start:json_end].strip()
                
                intelligence_data = json.loads(content)
            elif isinstance(content, dict):
                # Already a dictionary
                intelligence_data = content
            else:
                # Unexpected format, use fallback
                raise ValueError(f"Unexpected response type: {type(content)}")
                
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Warning: Could not parse LLM response: {e}")
            # Fallback if JSON parsing fails
            intelligence_data = {
                "recommendations": ["Weather data retrieved successfully"],
                "timing_advice": {
                    "outdoor_activities": "morning",
                    "sightseeing": "afternoon",
                    "dining": "evening"
                },
                "overall_suitability": "good"
            }
        
        # Build final intelligence object
        day_forecasts = []
        for forecast in state["parsed_forecasts"]:
            day_forecasts.append(DayForecast(
                date=forecast["date"],
                temperature_high=forecast["temp_high"],
                temperature_low=forecast["temp_low"],
                condition=forecast["condition"],
                precipitation_chance=forecast["precipitation_chance"],
                precipitation_mm=forecast["precipitation_mm"],
                wind_speed=forecast["wind_speed"],
                humidity=forecast["humidity"]
            ))
        
        intelligence = WeatherIntelligence(
            destination=state["destination"],
            days=day_forecasts,
            recommendations=intelligence_data.get("recommendations", []),
            timing_advice=intelligence_data.get("timing_advice", {}),
            overall_suitability=intelligence_data.get("overall_suitability", "good"),
            weather_alerts=state["weather_alerts"]
        )
        
        state["intelligence"] = intelligence
        return state
    
    def _build_weather_summary(self, forecasts: List[Dict[str, Any]]) -> str:
        """Build human-readable weather summary for LLM"""
        summary_lines = ["Weather Forecast:"]
        
        for i, forecast in enumerate(forecasts, 1):
            summary_lines.append(
                f"\nDay {i} ({forecast['date']}):"
                f"\n  - Condition: {forecast['condition']}"
                f"\n  - Temperature: {forecast['temp_low']}°C - {forecast['temp_high']}°C"
                f"\n  - Rain chance: {forecast['precipitation_chance']}%"
                f"\n  - Precipitation: {forecast['precipitation_mm']}mm"
                f"\n  - Wind: {forecast['wind_speed']} km/h"
                f"\n  - Humidity: {forecast['humidity']}%"
            )
        
        return "\n".join(summary_lines)
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute weather intelligence gathering.
        
        Args:
            input_data: Must contain 'destination' and 'dates'
        
        Returns:
            WeatherIntelligence as dictionary
        """
        # Validate input
        self.validate_input(input_data)
        
        # Prepare state
        initial_state = {
            "destination": input_data["destination"],
            "dates": input_data["dates"],
            "num_days": len(input_data["dates"]),
            "raw_weather": {},
            "parsed_forecasts": [],
            "weather_alerts": [],
            "intelligence": None
        }
        
        # Run LangGraph workflow
        result = self.graph.invoke(initial_state)
        
        # Return intelligence as dictionary (A2A handoff format)
        return result["intelligence"].model_dump()
