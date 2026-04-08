"""
Travel Planning Crew Agent

CrewAI-based multi-agent system for travel planning.
Implements BaseAgent interface with Agent Card for A2A communication.
"""

import os
from typing import Dict, Any
from crewai import Crew, Agent, Task, Process

from agents.base_agent import BaseAgent
from utils.agent_cards import AgentCard, AgentCapability


class PlanningCrewAgent(BaseAgent):
    """
    CrewAI-based planning crew with specialized agents.
    
    Sub-Agents:
    1. Itinerary Planner - Creates weather-adaptive day plans
    2. Budget Optimizer - Ensures costs stay within budget
    
    Capabilities:
    - Consumes weather intelligence from weather agent (A2A input)
    - Creates detailed day-by-day itineraries
    - Adapts activities based on weather conditions
    - Optimizes costs within budget constraints
    
    A2A Contract:
    - Input: destination, budget, dates, weather_intelligence
    - Output: Detailed itinerary with cost breakdown
    """
    
    def __init__(self, google_api_key: str):
        """
        Initialize planning crew.
        
        Args:
            google_api_key: Google Gemini API key for LLM
        """
        self.google_api_key = google_api_key
        
        # Set environment variable for CrewAI to use Gemini
        os.environ["GOOGLE_API_KEY"] = google_api_key
        
        self.crew = self._build_crew()
    
    def get_agent_card(self) -> AgentCard:
        """Declare planning capabilities via agent card"""
        return AgentCard(
            agent_id="planning-crew-agent",
            agent_name="Travel Planning Crew",
            version="1.0.0",
            capabilities=[
                AgentCapability.ITINERARY_PLANNING,
                AgentCapability.BUDGET_OPTIMIZATION
            ],
            input_schema={
                "type": "object",
                "properties": {
                    "destination": {
                        "type": "string",
                        "description": "Travel destination"
                    },
                    "budget": {
                        "type": "number",
                        "description": "Total budget in USD"
                    },
                    "dates": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of travel dates"
                    },
                    "weather_intelligence": {
                        "type": "object",
                        "description": "Weather intelligence from weather agent (A2A input)"
                    }
                },
                "required": ["destination", "budget", "dates", "weather_intelligence"]
            },
            output_schema={
                "type": "object",
                "properties": {
                    "itinerary": {"type": "object"},
                    "total_cost": {"type": "number"},
                    "budget_breakdown": {"type": "object"},
                    "weather_adaptations": {"type": "array"}
                }
            },
            description="Multi-agent crew for weather-adaptive travel planning with budget optimization. Consumes weather intelligence via A2A.",
            requires_api_keys=["GOOGLE_API_KEY"],
            status="active"
        )
    
    def _build_crew(self) -> Crew:
        """Build CrewAI agents and tasks"""
        
        # Agent 1: Itinerary Planner
        itinerary_planner = Agent(
            role="Senior Travel Coordinator",
            goal="Create detailed, weather-adaptive day-by-day travel itineraries",
            backstory="""You are an expert travel coordinator with 15 years of experience.
            You excel at creating personalized itineraries that adapt to weather conditions.
            You consider traveler preferences, local attractions, timing, and weather patterns
            to create optimal daily plans. You're known for your practical, actionable advice.""",
            llm="gemini/gemini-flash-lite-latest",  # Latest lite model
            verbose=True,
            allow_delegation=False
        )
        
        # Agent 2: Budget Optimizer
        budget_optimizer = Agent(
            role="Travel Budget Analyst",
            goal="Optimize travel costs while maintaining quality and staying within budget",
            backstory="""You are a skilled financial analyst specializing in travel economics.
            You understand the costs of accommodations, meals, transportation, and activities
            across different destinations. You're expert at finding the best value without
            compromising the travel experience. You provide detailed cost breakdowns.""",
            llm="gemini/gemini-flash-lite-latest",  # Latest lite model
            verbose=True,
            allow_delegation=False
        )
        
        # Task 1: Create itinerary based on weather
        planning_task = Task(
            description="""Create a detailed day-by-day travel itinerary for {destination}.

CRITICAL: Use the weather intelligence provided to adapt activities:
{weather_intelligence}

For each day:
1. Review the weather conditions and recommendations
2. Plan 3-5 activities appropriate for that day's weather
3. Specify timing for each activity (morning/afternoon/evening)
4. Include specific attraction names and locations
5. Add weather-specific notes (e.g., "Indoor backup due to rain forecast")

Weather adaptation rules:
- Rainy days (>50% chance): Prioritize museums, galleries, shopping, indoor markets
- Sunny days: Outdoor sightseeing, parks, walking tours
- Hot days (>30°C): Morning and evening activities, avoid midday sun
- Windy days: Avoid heights, boat trips; prefer sheltered locations

Trip duration: {num_days} days
Dates: {dates}""",
            agent=itinerary_planner,
            expected_output="""A detailed day-by-day itinerary with:
- Morning, afternoon, and evening activities for each day
- Specific attraction names and types
- Weather-adaptive notes
- Timing recommendations
- Travel logistics between locations"""
        )
        
        # Task 2: Budget optimization
        budget_task = Task(
            description="""Analyze the proposed itinerary and optimize costs for {destination}.

Budget: ${budget} USD
Duration: {num_days} days

Provide:
1. Detailed cost breakdown by category:
   - Accommodation (per night)
   - Meals (breakfast, lunch, dinner)
   - Transportation (local)
   - Activities and attractions (entry fees)
   - Miscellaneous

2. Total estimated cost
3. Budget optimization suggestions if over budget
4. Value recommendations (best bang for buck)

Ensure the itinerary stays within or under budget while maintaining quality.""",
            agent=budget_optimizer,
            expected_output="""Complete budget analysis with:
- Category-by-category cost breakdown
- Daily cost estimates
- Total trip cost
- Budget vs actual comparison
- Cost optimization suggestions
- Value tips"""
        )
        
        # Create crew with sequential process and Gemini configuration
        return Crew(
            agents=[itinerary_planner, budget_optimizer],
            tasks=[planning_task, budget_task],
            process=Process.sequential,
            verbose=True,
            manager_llm="gemini/gemini-flash-lite-latest"  # Latest lite model
        )
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute planning crew.
        
        Args:
            input_data: Must contain destination, budget, dates, and weather_intelligence
        
        Returns:
            Travel plan with itinerary and budget breakdown
        """
        # Validate input
        self.validate_input(input_data)
        
        print(f"\n  → Planning trip to {input_data['destination']}...")
        print(f"  → Budget: ${input_data['budget']} USD")
        print(f"  → Duration: {len(input_data['dates'])} days")
        
        # Format weather intelligence for crew
        weather_intel = input_data["weather_intelligence"]
        weather_summary = self._format_weather_for_crew(weather_intel)
        
        # Prepare inputs for crew
        crew_inputs = {
            "destination": input_data["destination"],
            "budget": input_data["budget"],
            "num_days": len(input_data["dates"]),
            "dates": ", ".join(input_data["dates"]),
            "weather_intelligence": weather_summary
        }
        
        # Execute crew
        result = self.crew.kickoff(inputs=crew_inputs)
        
        # Parse crew output and structure response
        return {
            "destination": input_data["destination"],
            "itinerary": str(result),  # Full crew output
            "total_days": len(input_data["dates"]),
            "budget": input_data["budget"],
            "weather_adaptations": weather_intel.get("recommendations", []),
            "status": "completed"
        }
    
    def _format_weather_for_crew(self, weather_intel: Dict[str, Any]) -> str:
        """Format weather intelligence for crew consumption"""
        lines = ["=== WEATHER INTELLIGENCE ===\n"]
        
        # Overall assessment
        lines.append(f"Overall Suitability: {weather_intel.get('overall_suitability', 'good').upper()}\n")
        
        # Day by day
        for i, day in enumerate(weather_intel.get("days", []), 1):
            lines.append(f"\nDay {i} ({day['date']}):")
            lines.append(f"  - Weather: {day['condition']}")
            lines.append(f"  - Temperature: {day['temperature_low']}°C - {day['temperature_high']}°C")
            lines.append(f"  - Rain chance: {day['precipitation_chance']}%")
            lines.append(f"  - Wind: {day['wind_speed']} km/h")
        
        # Recommendations
        lines.append("\n=== RECOMMENDATIONS ===")
        for rec in weather_intel.get("recommendations", []):
            lines.append(f"  • {rec}")
        
        # Timing advice
        lines.append("\n=== TIMING ADVICE ===")
        for activity_type, timing in weather_intel.get("timing_advice", {}).items():
            lines.append(f"  • {activity_type}: {timing}")
        
        # Alerts
        alerts = weather_intel.get("weather_alerts", [])
        if alerts:
            lines.append("\n=== WEATHER ALERTS ===")
            for alert in alerts:
                lines.append(f"  ⚠️ {alert}")
        
        return "\n".join(lines)
