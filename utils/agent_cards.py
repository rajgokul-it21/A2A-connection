"""
Agent Cards System for A2A Communication

This module defines the Agent Card pattern for proper agent-to-agent communication.
Agent Cards enable capability discovery, schema validation, and self-documentation.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Literal
from enum import Enum


class AgentCapability(str, Enum):
    """
    Enumeration of agent capabilities for discovery.
    
    Agents declare their capabilities via agent cards, and the orchestrator
    can discover agents by searching for specific capabilities.
    """
    WEATHER_ANALYSIS = "weather_analysis"
    ITINERARY_PLANNING = "itinerary_planning"
    BUDGET_OPTIMIZATION = "budget_optimization"
    LOCAL_EXPERTISE = "local_expertise"


class AgentCard(BaseModel):
    """
    Agent Card: Self-description of agent capabilities and contracts.
    
    This is the foundation of proper A2A communication. Each agent declares:
    - What it can do (capabilities)
    - What input it expects (input_schema)
    - What output it produces (output_schema)
    - What resources it needs (requires_api_keys)
    
    This enables:
    - Runtime capability discovery
    - Input/output validation
    - Self-documentation
    - Extensible agent systems
    """
    
    agent_id: str = Field(
        ..., 
        description="Unique identifier for the agent (e.g., 'weather-intelligence-agent')"
    )
    
    agent_name: str = Field(
        ..., 
        description="Human-readable agent name (e.g., 'Weather Intelligence Agent')"
    )
    
    version: str = Field(
        default="1.0.0", 
        description="Agent version for compatibility tracking"
    )
    
    capabilities: List[AgentCapability] = Field(
        ..., 
        description="List of capabilities this agent provides"
    )
    
    input_schema: Dict[str, Any] = Field(
        ..., 
        description="JSON Schema defining expected input structure"
    )
    
    output_schema: Dict[str, Any] = Field(
        ..., 
        description="JSON Schema defining output structure"
    )
    
    description: str = Field(
        ..., 
        description="Clear description of agent purpose and behavior"
    )
    
    requires_api_keys: List[str] = Field(
        default_factory=list,
        description="Required environment variables/API keys (e.g., ['GOOGLE_API_KEY'])"
    )
    
    status: Literal["active", "inactive", "maintenance"] = Field(
        default="active",
        description="Current operational status of the agent"
    )
    
    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "agent_id": "weather-intelligence-agent",
                "agent_name": "Weather Intelligence Agent",
                "version": "1.0.0",
                "capabilities": ["weather_analysis"],
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "destination": {"type": "string"},
                        "dates": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["destination", "dates"]
                },
                "output_schema": {"type": "object"},
                "description": "Fetches and interprets weather data",
                "requires_api_keys": ["GOOGLE_API_KEY", "WEATHERAPI_KEY"],
                "status": "active"
            }
        }
