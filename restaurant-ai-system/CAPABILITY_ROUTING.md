# TRUE A2A Capability-Based Routing

## Overview

This document explains how the AI-Powered Restaurant System implements **TRUE Agent-to-Agent (A2A) capability-based routing**, where the Host Agent dynamically discovers and routes to agents based on their advertised capabilities rather than hardcoded URLs.

## The Problem with "Fake" A2A

Many systems claim to be "A2A" but are actually just:
- Hardcoded function calls to specific URLs
- Static routing based on predefined mappings
- Sequential workflows with no real discovery

Example of "Fake" A2A:
```python
# ❌ NOT TRUE A2A - Hardcoded routing
if intent == "show_menu":
    response = requests.post("http://localhost:9001/execute", ...)
```

## TRUE A2A Implementation

### 1. Agent Cards with Capabilities

Each agent exposes a `.well-known/agent-card.json` endpoint that declares its **capabilities**:

**Menu Agent Card** (`localhost:9001/.well-known/agent-card.json`):
```json
{
  "name": "Menu Intelligence Agent",
  "framework": "LangGraph",
  "capabilities": [
    "menu_search",
    "item_lookup", 
    "dietary_filter",
    "menu_recommendations"
  ]
}
```

**Inventory Agent Card** (`localhost:9002/.well-known/agent-card.json`):
```json
{
  "name": "Inventory Intelligence Agent",
  "framework": "CrewAI",
  "capabilities": [
    "stock_check",
    "availability_verification",
    "alternative_suggestions"
  ]
}
```

**Pricing Agent Card** (`localhost:9003/.well-known/agent-card.json`):
```json
{
  "name": "Pricing Intelligence Agent",
  "framework": "LangChain",
  "capabilities": [
    "price_calculation",
    "discount_application",
    "order_validation"
  ]
}
```

### 2. Dynamic Agent Discovery

The Host Agent discovers agents at startup by:
1. Fetching agent cards from known URLs
2. Storing capability metadata
3. Building a capability → agent mapping

```python
def discover_agents(self):
    """Fetch agent cards from all known agents"""
    for agent_type, agent_info in self.agents.items():
        try:
            response = requests.get(
                f"{agent_info['url']}/.well-known/agent-card.json",
                timeout=5
            )
            card = response.json()
            agent_info['card'] = card
            print(f"✓ Discovered: {card.get('name')} with {len(card.get('capabilities', []))} capabilities")
        except Exception as e:
            print(f"✗ Failed to discover {agent_type}: {str(e)}")
```

### 3. Capability-Based Agent Lookup

Instead of hardcoded URLs, the Host Agent finds agents by what they **can do**:

```python
def find_agents_by_capability(self, capability: str) -> list:
    """
    TRUE A2A: Find all agents that have a specific capability
    This enables dynamic agent discovery based on what they CAN DO
    """
    matching_agents = []
    
    for agent_type, agent_info in self.agents.items():
        card = agent_info.get('card', {})
        capabilities = card.get('capabilities', [])
        
        if capability in capabilities:
            matching_agents.append({
                'type': agent_type,
                'url': agent_info['url'],
                'card': card,
                'name': card.get('name', 'Unknown'),
                'framework': card.get('framework', 'Unknown')
            })
    
    return matching_agents
```

### 4. Dynamic Routing

The routing logic now uses capability lookup instead of hardcoded URLs:

**Before (Hardcoded):**
```python
def _route_show_menu(self, query: str):
    # ❌ Hardcoded URL
    response = requests.post(
        f"{self.agents['menu']['url']}/execute",
        json={"message": query}
    )
```

**After (Capability-Based):**
```python
def _route_show_menu(self, query: str):
    # ✅ Dynamic capability lookup
    print(f"→ Finding agent with 'menu_search' capability")
    
    agents = self.find_agents_by_capability("menu_search")
    
    if not agents:
        return {"error": "No agent found with menu_search capability"}
    
    menu_agent = agents[0]
    print(f"→ Found: {menu_agent['name']} ({menu_agent['framework']})")
    
    response = requests.post(
        f"{menu_agent['url']}/execute",
        json={"message": query}
    )
```

### 5. Multi-Agent Capability Composition

For complex operations requiring multiple agents, the Host Agent finds all required capabilities:

```python
def _route_check_stock(self, query: str):
    # Find agents by multiple capabilities
    menu_agents = self.find_agents_by_capability("menu_search")
    stock_agents = self.find_agents_by_capability("stock_check")
    
    if not menu_agents or not stock_agents:
        missing = []
        if not menu_agents: missing.append("menu_search")
        if not stock_agents: missing.append("stock_check")
        return {"error": f"No agents found with capabilities: {', '.join(missing)}"}
    
    menu_agent = menu_agents[0]
    stock_agent = stock_agents[0]
    
    print(f"→ Found Menu: {menu_agent['name']} ({menu_agent['framework']})")
    print(f"→ Found Stock: {stock_agent['name']} ({stock_agent['framework']})")
    
    # Call both agents dynamically
    menu_result = requests.post(f"{menu_agent['url']}/execute", ...)
    stock_result = requests.post(f"{stock_agent['url']}/execute", ...)
```

## Verification

You can verify TRUE A2A routing by checking the response:

```bash
curl -X POST http://localhost:9000/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "show me the menu"}' | jq '.routing_method'
```

**Output:**
```json
"capability-based"
```

You'll also see capability discovery logs:

```
[Host Agent] → Finding agent with 'menu_search' capability
[Host Agent] → Found: Menu Intelligence Agent (LangGraph) at http://localhost:9001
```

## Benefits of TRUE A2A

1. **Loose Coupling**: Agents can be added/removed without changing routing logic
2. **Flexibility**: Any agent with the right capability can fulfill a request
3. **Scalability**: Easy to add redundant agents for load balancing
4. **Transparency**: Clear what each agent can do via agent cards
5. **Maintainability**: No hardcoded URLs or routing tables

## Comparison Table

| Feature | Fake A2A | TRUE A2A (This System) |
|---------|----------|------------------------|
| Agent Discovery | Hardcoded URLs | Dynamic via agent cards |
| Routing Logic | `if/else` with URLs | Capability-based lookup |
| Agent Metadata | None or static config | Self-describing agent cards |
| Flexibility | Must update code | Add/remove agents dynamically |
| Transparency | Opaque routing | Clear capability declarations |
| Verification | None | `routing_method: "capability-based"` |

## Implementation Checklist

- [x] Agent cards expose `capabilities` array
- [x] Host agent fetches and stores agent cards
- [x] `find_agents_by_capability()` method implemented
- [x] All routing methods use capability lookup
- [x] Response includes `routing_method: "capability-based"`
- [x] Logs show capability discovery in action
- [x] Multi-agent flows work with capability composition

## Next Steps for Production

For a production system, you could enhance this further:

1. **Service Registry**: Use etcd, Consul, or Kubernetes for agent registration
2. **Health Checks**: Verify agent capabilities are actually working
3. **Load Balancing**: Distribute load across multiple agents with same capability
4. **Capability Versioning**: Handle different versions of capabilities
5. **Dynamic Registration**: Agents register themselves on startup
6. **Capability Negotiation**: Match best agent based on capability metadata

---

**This is TRUE A2A routing!** 🎯
