"""
Base Agent Interface

All agents in the A2A system must implement this interface.
Ensures consistency and enables polymorphic agent handling.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from utils.agent_cards import AgentCard, AgentCapability
from jsonschema import validate, ValidationError


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the A2A system.
    
    This interface enforces:
    1. Agent card declaration (self-documentation)
    2. Execute contract (standardized task execution)
    3. Input validation (schema-based)
    
    Benefits:
    - Polymorphic agent handling in orchestrator
    - Consistent API across all agents
    - Runtime validation
    - Self-documenting capabilities
    """
    
    @abstractmethod
    def get_agent_card(self) -> AgentCard:
        """
        Return this agent's capability card.
        
        This is how agents declare:
        - What they can do (capabilities)
        - What inputs they expect (input_schema)
        - What outputs they produce (output_schema)
        - What resources they need (requires_api_keys)
        
        Must be implemented by all agents.
        """
        pass
    
    @abstractmethod
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the agent's primary task.
        
        Args:
            input_data: Must conform to agent card's input_schema
        
        Returns:
            Output conforming to agent card's output_schema
        
        The orchestrator calls this method to invoke agent functionality.
        """
        pass
    
    def validate_input(self, input_data: Dict[str, Any]) -> bool:
        """
        Validate input against agent card's input schema.
        
        Raises:
            ValueError: If input doesn't match schema
        
        Returns:
            True if valid
        """
        card = self.get_agent_card()
        
        try:
            validate(instance=input_data, schema=card.input_schema)
            return True
        except ValidationError as e:
            raise ValueError(
                f"Input validation failed for {card.agent_name}: {e.message}"
            )
    
    def get_capabilities(self) -> List[AgentCapability]:
        """
        Return list of capabilities this agent provides.
        Used by orchestrator for capability-based discovery.
        """
        return self.get_agent_card().capabilities
    
    def get_id(self) -> str:
        """Return agent's unique identifier"""
        return self.get_agent_card().agent_id
    
    def get_name(self) -> str:
        """Return agent's human-readable name"""
        return self.get_agent_card().agent_name
    
    def get_status(self) -> str:
        """Return agent's current operational status"""
        return self.get_agent_card().status
    
    def __repr__(self) -> str:
        """String representation for debugging"""
        card = self.get_agent_card()
        return f"<{self.__class__.__name__}: {card.agent_name} (v{card.version})>"
