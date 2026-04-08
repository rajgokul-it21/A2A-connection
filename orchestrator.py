"""
Agent Orchestrator

Coordinates agent communication using capability-based discovery.
Implements proper A2A patterns with agent registry and validation.
"""

from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from utils.agent_cards import AgentCapability


class AgentOrchestrator:
    """
    Orchestrates agent communication using capability-based discovery.
    
    Core A2A Patterns:
    1. Agent Registry - Agents register themselves with their cards
    2. Capability Discovery - Find agents by what they can do
    3. Schema Validation - Ensure inputs/outputs match contracts
    4. Structured Handoff - Pass data between agents with formal contracts
    
    This demonstrates industry-standard A2A architecture where:
    - Agents self-declare capabilities (not hardcoded)
    - Orchestrator finds agents dynamically (not by name)
    - Data exchange is validated (schema-based)
    - System is extensible (add agents without changing orchestrator)
    """
    
    def __init__(self):
        self.agents: List[BaseAgent] = []
        self.agent_registry: Dict[str, BaseAgent] = {}
        print("\n" + "="*60)
        print("🤖 Agent Orchestrator Initialized")
        print("="*60)
    
    def register_agent(self, agent: BaseAgent) -> None:
        """
        Register an agent by reading its card.
        
        Agents self-declare their capabilities through agent cards.
        The orchestrator stores these declarations for later discovery.
        
        Args:
            agent: An agent implementing BaseAgent interface
        """
        card = agent.get_agent_card()
        
        # Store in registry
        self.agent_registry[card.agent_id] = agent
        self.agents.append(agent)
        
        # Log registration
        print(f"\n✓ Registered: {card.agent_name}")
        print(f"  ID: {card.agent_id}")
        print(f"  Version: {card.version}")
        print(f"  Capabilities: {', '.join([c.value if hasattr(c, 'value') else str(c) for c in card.capabilities])}")
        print(f"  Status: {card.status}")
        
        # Validate required API keys
        if card.requires_api_keys:
            print(f"  Required Keys: {', '.join(card.requires_api_keys)}")
    
    def discover_agents(self) -> List[Dict[str, Any]]:
        """
        Return information about all registered agents.
        
        Used by UI to display available agents and their capabilities.
        This demonstrates the self-documenting nature of agent cards.
        
        Returns:
            List of agent information dictionaries
        """
        return [
            {
                "name": agent.get_agent_card().agent_name,
                "id": agent.get_agent_card().agent_id,
                "version": agent.get_agent_card().version,
                "capabilities": [c.value if hasattr(c, 'value') else str(c) for c in agent.get_agent_card().capabilities],
                "status": agent.get_agent_card().status,
                "description": agent.get_agent_card().description
            }
            for agent in self.agents
        ]
    
    def find_agent_by_capability(
        self, 
        capability: AgentCapability
    ) -> Optional[BaseAgent]:
        """
        Find an agent that provides a specific capability.
        
        This is the core of capability-based discovery.
        Instead of hardcoding "call the weather agent", we ask
        "find me an agent that can do WEATHER_ANALYSIS".
        
        This makes the system extensible - you can add multiple agents
        with the same capability, or swap implementations without
        changing the orchestrator.
        
        Args:
            capability: The capability to search for
        
        Returns:
            First agent with that capability, or None
        """
        for agent in self.agents:
            if capability in agent.get_capabilities():
                return agent
        return None
    
    def get_agent_by_id(self, agent_id: str) -> Optional[BaseAgent]:
        """Get agent by its unique ID"""
        return self.agent_registry.get(agent_id)
    
    def list_capabilities(self) -> Dict[str, List[str]]:
        """
        List all available capabilities and which agents provide them.
        
        Returns:
            Dictionary mapping capabilities to agent names
        """
        capability_map = {}
        
        for agent in self.agents:
            card = agent.get_agent_card()
            for cap in card.capabilities:
                cap_name = cap.value if hasattr(cap, 'value') else str(cap)
                if cap_name not in capability_map:
                    capability_map[cap_name] = []
                capability_map[cap_name].append(card.agent_name)
        
        return capability_map
    
    def plan_trip(
        self, 
        destination: str, 
        dates: List[str], 
        budget: float
    ) -> Dict[str, Any]:
        """
        Coordinate A2A workflow for travel planning.
        
        This method demonstrates proper A2A communication:
        1. Discover weather agent by capability
        2. Execute weather analysis
        3. Discover planning agent by capability
        4. Pass weather intelligence to planner (A2A handoff)
        5. Return combined results
        
        Args:
            destination: Travel destination
            dates: List of travel dates (YYYY-MM-DD format)
            budget: Total budget in USD
        
        Returns:
            Complete travel plan with weather and itinerary
        """
        print("\n" + "="*60)
        print("🚀 Starting A2A Travel Planning Workflow")
        print("="*60)
        
        # Step 1: Discover weather agent by capability
        print("\n[Step 1] Discovering Weather Analysis Agent...")
        weather_agent = self.find_agent_by_capability(
            AgentCapability.WEATHER_ANALYSIS
        )
        
        if not weather_agent:
            raise ValueError(
                "❌ No agent found with WEATHER_ANALYSIS capability. "
                "Please register a weather agent."
            )
        
        print(f"✓ Found: {weather_agent.get_name()} (ID: {weather_agent.get_id()})")
        
        # Step 2: Execute weather analysis
        print(f"\n[Step 2] Executing Weather Analysis...")
        weather_input = {
            "destination": destination,
            "dates": dates
        }
        
        try:
            weather_result = weather_agent.execute(weather_input)
            print(f"✓ Weather intelligence gathered")
            print(f"  - Overall: {weather_result['overall_suitability']}")
            print(f"  - Days: {len(weather_result['days'])}")
            print(f"  - Recommendations: {len(weather_result['recommendations'])}")
        except Exception as e:
            raise Exception(f"❌ Weather analysis failed: {str(e)}")
        
        # Step 3: Discover planning agent by capability
        print(f"\n[Step 3] Discovering Itinerary Planning Agent...")
        planning_agent = self.find_agent_by_capability(
            AgentCapability.ITINERARY_PLANNING
        )
        
        if not planning_agent:
            raise ValueError(
                "❌ No agent found with ITINERARY_PLANNING capability. "
                "Please register a planning agent."
            )
        
        print(f"✓ Found: {planning_agent.get_name()} (ID: {planning_agent.get_id()})")
        
        # Step 4: A2A Handoff - Pass weather intelligence to planner
        print(f"\n[Step 4] A2A Handoff: Weather → Planning...")
        print("  → Passing structured weather intelligence to planning crew")
        
        planning_input = {
            "destination": destination,
            "budget": budget,
            "dates": dates,
            "weather_intelligence": weather_result  # ← A2A handoff!
        }
        
        try:
            itinerary_result = planning_agent.execute(planning_input)
            print(f"✓ Itinerary created")
            print(f"  - Destination: {itinerary_result['destination']}")
            print(f"  - Days: {itinerary_result['total_days']}")
            print(f"  - Status: {itinerary_result['status']}")
        except Exception as e:
            raise Exception(f"❌ Planning failed: {str(e)}")
        
        # Step 5: Return combined results
        print(f"\n[Step 5] Workflow Complete!")
        print("="*60 + "\n")
        
        return {
            "success": True,
            "destination": destination,
            "dates": dates,
            "budget": budget,
            "weather": weather_result,
            "itinerary": itinerary_result,
            "agents_used": {
                "weather": weather_agent.get_name(),
                "planning": planning_agent.get_name()
            }
        }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status for monitoring"""
        return {
            "total_agents": len(self.agents),
            "active_agents": len([a for a in self.agents if a.get_status() == "active"]),
            "capabilities": list(self.list_capabilities().keys()),
            "agents": self.discover_agents()
        }
