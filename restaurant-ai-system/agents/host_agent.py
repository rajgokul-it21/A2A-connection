"""
Host Agent - LangChain Router + Gemini

Intelligent routing agent that detects intent and dynamically routes to specialists.
Uses Gemini for natural language understanding and conversation management.
"""

from flask import Flask, jsonify, request
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from datetime import datetime, time as dt_time
import requests
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Business hours
OPEN_TIME = dt_time(10, 0)
CLOSE_TIME = dt_time(22, 0)


class HostAgent:
    """LangChain-based intelligent routing agent"""
    
    def __init__(self, google_api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-lite-latest",
            google_api_key=google_api_key,
            temperature=0.2  # Lower temperature for more consistent routing
        )
        self.agents = {}
        self.conversation_history = []
        self.discover_agents()
    
    def discover_agents(self):
        """A2A Protocol: Discover all specialist agents"""
        agent_urls = {
            "menu": "http://localhost:9001",
            "inventory": "http://localhost:9002",
            "pricing": "http://localhost:9003"
        }
        
        print("\n" + "="*70)
        print("🔍 A2A AGENT DISCOVERY (Host Agent)")
        print("="*70)
        
        for agent_type, url in agent_urls.items():
            try:
                response = requests.get(
                    f"{url}/.well-known/agent-card.json",
                    timeout=2
                )
                card = response.json()
                self.agents[agent_type] = {
                    "card": card,
                    "url": url
                }
                framework = card.get('framework', 'Unknown')
                print(f"✓ Discovered: {card['name']}")
                print(f"  Framework: {framework}")
                print(f"  URL: {url}")
            except Exception as e:
                print(f"✗ Could not discover {agent_type} agent at {url}")
                print(f"  Error: {str(e)}")
        
        print("="*70 + "\n")
    
    def detect_intent_and_route(self, user_query: str) -> dict:
        """
        Use Gemini to understand user intent and decide routing
        
        This is the KEY to dynamic A2A routing!
        """
        
        # Build context from conversation history
        history_context = ""
        if self.conversation_history:
            recent = self.conversation_history[-3:]  # Last 3 turns
            history_context = "Recent conversation:\n" + "\n".join([
                f"User: {turn['query']}\nIntent: {turn.get('intent', 'unknown')}"
                for turn in recent
            ])
        
        prompt = f"""You are an intelligent routing agent for a restaurant ordering system.
Analyze the user's query and determine the intent and which specialist agents to call.

{history_context}

Current user query: "{user_query}"

Available specialist agents:
1. MENU AGENT (LangGraph) - Menu display, item search, dietary filters, recommendations
2. INVENTORY AGENT (CrewAI) - Stock checking, availability verification
3. PRICING AGENT (LangChain) - Price calculation, discounts, totals

Determine:
1. What is the user asking for?
2. Which agent(s) should handle this?
3. What information do the agents need?

Return ONLY valid JSON:
{{
    "intent": "show_menu|check_stock|calculate_price|check_hours|general_question",
    "confidence": 0.0-1.0,
    "agents_needed": ["menu"] or ["menu", "inventory"] or ["menu", "pricing"],
    "reasoning": "brief explanation",
    "parameters": {{
        "query": "refined query for agents",
        "items": {{"item_id": quantity}} if needed,
        "context": "any additional context"
    }}
}}

Examples:
- "Show me the menu" → {{"intent": "show_menu", "agents_needed": ["menu"]}}
- "Do you have pizza?" → {{"intent": "check_stock", "agents_needed": ["menu", "inventory"]}}
- "How much for 2 pizzas?" → {{"intent": "calculate_price", "agents_needed": ["menu", "pricing"]}}
"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Parse JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            routing_decision = json.loads(content.strip())
            
            # Store in conversation history
            self.conversation_history.append({
                "query": user_query,
                "intent": routing_decision.get("intent"),
                "timestamp": datetime.now().isoformat()
            })
            
            return routing_decision
            
        except Exception as e:
            print(f"[Host Agent] Intent detection error: {e}")
            # Fallback to simple pattern matching
            return self._fallback_intent_detection(user_query)
    
    def _fallback_intent_detection(self, query: str) -> dict:
        """Fallback intent detection using simple pattern matching"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['menu', 'show', 'have', 'available', 'options']):
            if any(word in query_lower for word in ['stock', 'available', 'do you have']):
                return {
                    "intent": "check_stock",
                    "confidence": 0.7,
                    "agents_needed": ["menu", "inventory"],
                    "reasoning": "Fallback: detected stock check keywords",
                    "parameters": {"query": query}
                }
            return {
                "intent": "show_menu",
                "confidence": 0.7,
                "agents_needed": ["menu"],
                "reasoning": "Fallback: detected menu keywords",
                "parameters": {"query": query}
            }
        
        elif any(word in query_lower for word in ['price', 'cost', 'how much', 'total']):
            return {
                "intent": "calculate_price",
                "confidence": 0.7,
                "agents_needed": ["menu", "pricing"],
                "reasoning": "Fallback: detected pricing keywords",
                "parameters": {"query": query}
            }
        
        else:
            return {
                "intent": "show_menu",
                "confidence": 0.5,
                "agents_needed": ["menu"],
                "reasoning": "Fallback: default to menu",
                "parameters": {"query": query}
            }
    
    def execute_routing(self, routing_decision: dict, original_query: str) -> dict:
        """Execute the routing plan by calling appropriate agents"""
        
        intent = routing_decision["intent"]
        agents_needed = routing_decision["agents_needed"]
        params = routing_decision.get("parameters", {})
        
        print(f"\n[Host Agent] Routing Plan:")
        print(f"  Intent: {intent}")
        print(f"  Confidence: {routing_decision.get('confidence', 'N/A')}")
        print(f"  Agents: {', '.join(agents_needed)}")
        print(f"  Reasoning: {routing_decision.get('reasoning', 'N/A')}")
        
        # Route based on intent
        if intent == "show_menu":
            return self._route_show_menu(original_query)
        
        elif intent == "check_stock":
            return self._route_check_stock(original_query)
        
        elif intent == "calculate_price":
            return self._route_calculate_price(original_query)
        
        elif intent == "check_hours":
            return self._handle_hours_check()
        
        else:
            # Default fallback
            return self._route_show_menu(original_query)
    
    def _route_show_menu(self, query: str) -> dict:
        """Route to Menu Agent only"""
        print(f"[Host Agent] → Calling Menu Agent (LangGraph)")
        
        try:
            response = requests.post(
                f"{self.agents['menu']['url']}/execute",
                json={"message": query},
                timeout=10
            )
            result = response.json()
            
            return {
                "success": True,
                "intent": "show_menu",
                "result": result.get("result", {}),
                "agents_called": ["Menu Agent (LangGraph)"],
                "framework_used": "LangGraph"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Menu Agent error: {str(e)}",
                "intent": "show_menu"
            }
    
    def _route_check_stock(self, query: str) -> dict:
        """Route to Menu Agent + Inventory Agent"""
        print(f"[Host Agent] → Calling Menu Agent + Inventory Agent")
        
        try:
            # Step 1: Get items from Menu Agent
            menu_response = requests.post(
                f"{self.agents['menu']['url']}/execute",
                json={"message": query},
                timeout=10
            ).json()
            
            menu_result = menu_response.get("result", {})
            
            if menu_result.get("type") == "menu_results" and menu_result.get("items"):
                items = menu_result["items"]
                
                # Step 2: Check stock with Inventory Agent
                # Extract quantities (simple: assume 1 of each)
                items_to_check = {item["id"]: 1 for item in items[:3]}  # Limit to 3 items
                
                inventory_response = requests.post(
                    f"{self.agents['inventory']['url']}/execute",
                    json={"items": items_to_check},
                    timeout=10
                ).json()
                
                return {
                    "success": True,
                    "intent": "check_stock",
                    "menu_results": menu_result,
                    "inventory_results": inventory_response.get("result", {}),
                    "agents_called": [
                        "Menu Agent (LangGraph)",
                        "Inventory Agent (CrewAI)"
                    ],
                    "frameworks_used": ["LangGraph", "CrewAI"]
                }
            else:
                return {
                    "success": False,
                    "error": "Could not find items in menu",
                    "menu_results": menu_result
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Stock check error: {str(e)}",
                "intent": "check_stock"
            }
    
    def _route_calculate_price(self, query: str) -> dict:
        """Route to Menu Agent + Pricing Agent"""
        print(f"[Host Agent] → Calling Menu Agent + Pricing Agent")
        
        try:
            # Step 1: Get items from Menu Agent
            menu_response = requests.post(
                f"{self.agents['menu']['url']}/execute",
                json={"message": query},
                timeout=10
            ).json()
            
            menu_result = menu_response.get("result", {})
            
            if menu_result.get("type") == "menu_results" and menu_result.get("items"):
                items = menu_result["items"]
                
                # Extract quantities from query using regex
                quantities = self._extract_quantities(query, items)
                
                # Step 2: Calculate pricing
                pricing_items = {
                    item["id"]: {
                        "quantity": quantities.get(item["id"], 1),
                        "price": item["price"],
                        "name": item["name"]
                    }
                    for item in items[:3]  # Limit to first 3 items
                }
                
                pricing_response = requests.post(
                    f"{self.agents['pricing']['url']}/execute",
                    json={"items": pricing_items},
                    timeout=10
                ).json()
                
                return {
                    "success": True,
                    "intent": "calculate_price",
                    "menu_results": menu_result,
                    "pricing_results": pricing_response.get("result", {}),
                    "agents_called": [
                        "Menu Agent (LangGraph)",
                        "Pricing Agent (LangChain)"
                    ],
                    "frameworks_used": ["LangGraph", "LangChain"]
                }
            else:
                return {
                    "success": False,
                    "error": "Could not find items in menu",
                    "menu_results": menu_result
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Pricing calculation error: {str(e)}",
                "intent": "calculate_price"
            }
    
    def _extract_quantities(self, query: str, items: list) -> dict:
        """Extract quantities from natural language query"""
        quantities = {}
        
        # Look for patterns like "2 pizzas" or "pizza x2"
        for item in items:
            item_id = item["id"]
            item_name = item["name"].lower()
            
            patterns = [
                rf'(\d+)\s*(?:x\s*)?{item_id}',
                rf'{item_id}\s*(?:x\s*)?(\d+)',
                rf'(\d+)\s*{item_name}',
                rf'{item_name}\s*(?:x\s*)?(\d+)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, query.lower())
                if match:
                    quantities[item_id] = int(match.group(1))
                    break
            
            if item_id not in quantities:
                if item_id in query.lower() or item_name in query.lower():
                    quantities[item_id] = 1
        
        return quantities
    
    def _handle_hours_check(self) -> dict:
        """Handle business hours check"""
        now = datetime.now().time()
        is_open = OPEN_TIME <= now <= CLOSE_TIME
        
        return {
            "success": True,
            "intent": "check_hours",
            "is_open": is_open,
            "hours": f"{OPEN_TIME.strftime('%I:%M %p')} - {CLOSE_TIME.strftime('%I:%M %p')}",
            "message": f"We're {'open' if is_open else 'closed'} right now!",
            "agents_called": ["Host Agent (Direct)"]
        }


# Initialize host agent
google_api_key = os.getenv("GOOGLE_API_KEY")
if not google_api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment variables")
    exit(1)

host_agent = HostAgent(google_api_key)


@app.route('/chat', methods=['POST'])
def chat():
    """
    Main conversational endpoint - handles multi-turn conversations
    This is the KEY endpoint for dynamic A2A routing!
    """
    data = request.json
    user_query = data.get('message', '')
    
    if not user_query:
        return jsonify({
            "success": False,
            "error": "No message provided"
        }), 400
    
    print(f"\n{'='*70}")
    print(f"[Host Agent] New Query: {user_query}")
    print(f"{'='*70}")
    
    try:
        # Step 1: Detect intent and plan routing
        routing_decision = host_agent.detect_intent_and_route(user_query)
        
        # Step 2: Execute routing plan
        result = host_agent.execute_routing(routing_decision, user_query)
        
        # Add routing metadata
        result["routing_decision"] = routing_decision
        result["query"] = user_query
        
        return jsonify(result)
        
    except Exception as e:
        print(f"[Host Agent] Error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "query": user_query
        }), 500


@app.route('/discover', methods=['GET'])
def discover():
    """Return discovered agents"""
    return jsonify({
        "agents": [
            {
                "type": agent_type,
                "card": agent_data['card'],
                "url": agent_data['url']
            }
            for agent_type, agent_data in host_agent.agents.items()
        ],
        "total": len(host_agent.agents)
    })


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent": "host-agent-001",
        "framework": "LangChain (Router)",
        "llm": "Gemini Flash Lite",
        "discovered_agents": len(host_agent.agents),
        "is_open": OPEN_TIME <= datetime.now().time() <= CLOSE_TIME
    })


if __name__ == '__main__':
    print("\n" + "="*70)
    print("🤖 HOST AGENT - AI-Powered Restaurant System")
    print("="*70)
    print(f"Agent ID: host-agent-001")
    print(f"Framework: LangChain (Intelligent Router)")
    print(f"LLM: Google Gemini Flash Lite")
    print(f"Port: 9000")
    print(f"Main Endpoint: POST /chat")
    print(f"Business Hours: {OPEN_TIME.strftime('%I:%M %p')} - {CLOSE_TIME.strftime('%I:%M %p')}")
    print("="*70)
    print("\nCapabilities:")
    print("  ✓ Intent Detection (Gemini-powered)")
    print("  ✓ Dynamic Agent Routing")
    print("  ✓ Conversation History Management")
    print("  ✓ Multi-Agent Orchestration")
    print("="*70)
    app.run(host='0.0.0.0', port=9000, debug=True)
