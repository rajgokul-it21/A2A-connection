"""
Menu Intelligence Agent - LangGraph + Gemini

Uses LangGraph for stateful workflow and Gemini for intelligent menu search.
Handles natural language queries, dietary filters, and smart recommendations.
"""

from flask import Flask, jsonify, request
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from typing import TypedDict, List, Dict, Any
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Load menu data
MENU_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'menu.json')
with open(MENU_FILE, 'r') as f:
    MENU = json.load(f)


class MenuState(TypedDict):
    """State definition for LangGraph workflow"""
    query: str
    intent: Dict[str, Any]
    raw_menu: List[Dict]
    filtered_items: List[Dict]
    recommendations: str
    response: str


class MenuIntelligenceAgent:
    """LangGraph-based intelligent menu agent"""
    
    def __init__(self, google_api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-lite-latest",
            google_api_key=google_api_key,
            temperature=0.3
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(MenuState)
        
        # Add nodes
        workflow.add_node("parse_intent", self._parse_intent)
        workflow.add_node("filter_menu", self._filter_menu)
        workflow.add_node("generate_recommendations", self._generate_recommendations)
        workflow.add_node("format_response", self._format_response)
        
        # Define edges
        workflow.set_entry_point("parse_intent")
        workflow.add_edge("parse_intent", "filter_menu")
        workflow.add_edge("filter_menu", "generate_recommendations")
        workflow.add_edge("generate_recommendations", "format_response")
        workflow.add_edge("format_response", END)
        
        return workflow.compile()
    
    def _parse_intent(self, state: MenuState) -> MenuState:
        """Node 1: Use Gemini to understand user intent"""
        
        prompt = f"""Analyze this user query about a restaurant menu: "{state['query']}"

Extract the following information and return ONLY valid JSON:
{{
    "intent_type": "show_all|search_specific|dietary_filter|recommendation",
    "item_keywords": ["keyword1", "keyword2"],
    "dietary_requirements": ["vegan", "vegetarian"] or [],
    "preferences": ["spicy", "cheap", "healthy"] or [],
    "category": "main|drink|side|all"
}}

IMPORTANT: Extract item names WITHOUT quantities. For example:
- "60 burger" → extract just ["burger"]
- "3 pizzas" → extract just ["pizza"]
- "2 cokes and 1 fries" → extract ["coke", "fries"]

Examples:
- "Show me the menu" → {{"intent_type": "show_all", "category": "all"}}
- "Do you have pizza?" → {{"intent_type": "search_specific", "item_keywords": ["pizza"]}}
- "is 60 burger available?" → {{"intent_type": "search_specific", "item_keywords": ["burger"]}}
- "Show vegan options" → {{"intent_type": "dietary_filter", "dietary_requirements": ["vegan"]}}
"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Parse JSON from response
            content = response.content
            
            # Handle LangChain's new response format (list of dicts)
            if isinstance(content, list):
                content = content[0]['text']
            
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            intent = json.loads(content.strip())
            state["intent"] = intent
            state["raw_menu"] = list(MENU.values())
            
            print(f"[Menu Agent] Parsed intent: {intent}")
            
        except Exception as e:
            print(f"[Menu Agent] Intent parsing error: {e}")
            print(f"[Menu Agent] Raw response: {response.content if 'response' in locals() else 'No response'}")
            # Fallback to show all
            state["intent"] = {
                "intent_type": "show_all",
                "item_keywords": [],
                "dietary_requirements": [],
                "preferences": [],
                "category": "all"
            }
            state["raw_menu"] = list(MENU.values())
        
        return state
    
    def _filter_menu(self, state: MenuState) -> MenuState:
        """Node 2: Filter menu based on parsed intent"""
        
        intent = state["intent"]
        filtered = state["raw_menu"]
        
        # Filter by keywords - improved fuzzy matching
        if intent.get("item_keywords"):
            keywords = [k.lower() for k in intent["item_keywords"]]
            filtered = []
            
            for item in state["raw_menu"]:
                item_name_lower = item["name"].lower()
                item_id_lower = item["id"].lower()
                item_desc_lower = item["description"].lower()
                
                # Check if ALL keywords appear somewhere in the item
                # This handles "cheese burger" matching "Cheeseburger"
                all_keywords_match = all(
                    kw in item_name_lower or 
                    kw in item_id_lower or 
                    kw in item_desc_lower 
                    for kw in keywords
                )
                
                if all_keywords_match:
                    filtered.append(item)
        
        # Filter by dietary requirements
        if intent.get("dietary_requirements"):
            dietary_reqs = [d.lower() for d in intent["dietary_requirements"]]
            filtered = [
                item for item in filtered
                if any(req in [d.lower() for d in item.get("dietary", [])] 
                      for req in dietary_reqs)
            ]
        
        # Filter by category
        if intent.get("category") and intent["category"] != "all":
            filtered = [
                item for item in filtered
                if item["category"] == intent["category"]
            ]
        
        state["filtered_items"] = filtered
        print(f"[Menu Agent] Filtered {len(filtered)} items from {len(state['raw_menu'])} total")
        print(f"[Menu Agent] Keywords used: {intent.get('item_keywords', [])}")
        if filtered:
            print(f"[Menu Agent] Matched items: {[item['name'] for item in filtered]}")
        return state
    
    def _generate_recommendations(self, state: MenuState) -> MenuState:
        """Node 3: Use Gemini to generate smart recommendations"""
        
        if not state["filtered_items"]:
            # Use LLM to suggest alternatives ONLY if there are close matches
            all_items_text = "\n".join([
                f"- {item['name']} (ID: {item['id']}): ${item['price']:.2f} - {item['description']}"
                for item in state["raw_menu"]
            ])
            
            prompt = f"""The user asked: "{state['query']}"

We couldn't find exact matches. Here's our menu:

{all_items_text}

IMPORTANT: Only suggest items if they are SEMANTICALLY SIMILAR to what the user asked for.
- If they asked for "burger", ONLY suggest burger items
- If they asked for "pizza", ONLY suggest pizza items  
- If they asked for "drink", ONLY suggest drinks

If NO items are similar, respond: "I couldn't find [item name] on our menu. Would you like to see our full menu?"

If you DO find similar items, explain which item matches and why."""

            try:
                response = self.llm.invoke([HumanMessage(content=prompt)])
                
                # Handle LangChain's new response format (list of dicts)
                content = response.content
                if isinstance(content, list):
                    content = content[0]['text']
                
                state["recommendations"] = content
                
                # Only extract items if the LLM explicitly mentioned them
                # Be very strict - only add if the item name appears in the response
                mentioned_items = []
                content_lower = content.lower()
                
                # Don't add items if the LLM said it couldn't find anything
                if "couldn't find" not in content_lower and "not found" not in content_lower:
                    for item in state["raw_menu"]:
                        # Must be an exact name match in the response
                        if item['name'].lower() in content_lower:
                            mentioned_items.append(item)
                            print(f"[Menu Agent] LLM suggested: {item['name']}")
                
                if mentioned_items:
                    state["filtered_items"] = mentioned_items
                else:
                    print(f"[Menu Agent] LLM found no suitable alternatives")
                
            except Exception as e:
                print(f"[Menu Agent] Recommendation error: {e}")
                state["recommendations"] = f"I couldn't find items matching '{state['query']}'. Would you like to see our full menu?"
            
            return state
        
        # Format items for LLM
        items_text = "\n".join([
            f"- {item['name']}: ${item['price']:.2f} ({item['description']})"
            for item in state["filtered_items"][:5]  # Limit to avoid token limits
        ])
        
        prompt = f"""Based on the user query "{state['query']}" and these menu items:

{items_text}

Generate friendly recommendations in 2-3 sentences. Consider:
1. Which item best matches their request
2. Popular pairings
3. Special features (dietary options, value, etc.)

Be conversational and helpful."""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Handle LangChain's new response format (list of dicts)
            content = response.content
            if isinstance(content, list):
                content = content[0]['text']
            
            state["recommendations"] = content
        except Exception as e:
            print(f"[Menu Agent] Recommendation error: {e}")
            state["recommendations"] = "Here are the items I found for you!"
        
        return state
    
    def _format_response(self, state: MenuState) -> MenuState:
        """Node 4: Format final response"""
        
        if not state["filtered_items"]:
            # Return structured format even when no items found
            state["response"] = {
                "type": "menu_results",
                "query": state["query"],
                "items_found": 0,
                "items": [],
                "categorized": {},
                "recommendations": f"I couldn't find any items matching '{state['query']}'. Would you like to see our full menu?",
                "intent": state["intent"]
            }
            return state
        
        # Organize by category
        categorized = {}
        for item in state["filtered_items"]:
            cat = item["category"]
            if cat not in categorized:
                categorized[cat] = []
            categorized[cat].append(item)
        
        state["response"] = {
            "type": "menu_results",
            "query": state["query"],
            "items_found": len(state["filtered_items"]),
            "items": state["filtered_items"],
            "categorized": categorized,
            "recommendations": state["recommendations"],
            "intent": state["intent"]
        }
        
        return state
    
    def execute(self, query: str) -> Dict[str, Any]:
        """Execute the LangGraph workflow"""
        initial_state = {
            "query": query,
            "intent": {},
            "raw_menu": [],
            "filtered_items": [],
            "recommendations": "",
            "response": ""
        }
        
        result = self.graph.invoke(initial_state)
        return result["response"]


# Initialize agent
google_api_key = os.getenv("GOOGLE_API_KEY")
if not google_api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment variables")
    exit(1)

menu_agent = MenuIntelligenceAgent(google_api_key)


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Menu Intelligence Agent",
        "agentId": "menu-intelligence-agent-001",
        "description": "AI-powered menu search using LangGraph + Google Gemini",
        "framework": "LangGraph",
        "llm": "Google Gemini Flash Lite",
        "url": "http://localhost:9001/",
        "version": "1.0.0",
        "capabilities": [
            "menu_search",
            "item_lookup", 
            "dietary_filter",
            "menu_recommendations"
        ],
        "skills": [
            {
                "id": "intelligent_search",
                "name": "Intelligent Menu Search",
                "description": "Uses Gemini LLM to understand natural language queries",
                "capability": "menu_search"
            },
            {
                "id": "smart_recommendations",
                "name": "Smart Recommendations",
                "description": "AI-generated recommendations based on user preferences",
                "capability": "menu_recommendations"
            },
            {
                "id": "dietary_filtering",
                "name": "Dietary Filtering",
                "description": "Filters menu by dietary requirements (vegan, vegetarian)",
                "capability": "dietary_filter"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    query = data.get('message', '')
    
    print(f"[Menu Intelligence Agent] Processing query: {query}")
    
    try:
        result = menu_agent.execute(query)
        return jsonify({
            "agentId": "menu-intelligence-agent-001",
            "result": result,
            "status": "completed",
            "framework": "LangGraph",
            "llm_used": "Gemini Flash Lite"
        })
    except Exception as e:
        print(f"[Menu Agent] Error: {e}")
        return jsonify({
            "agentId": "menu-intelligence-agent-001",
            "result": {
                "type": "error",
                "message": str(e)
            },
            "status": "error"
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent": "menu-intelligence-agent-001",
        "framework": "LangGraph",
        "llm": "Gemini Flash Lite",
        "items_in_menu": len(MENU)
    })


if __name__ == '__main__':
    print("="*70)
    print("🍕 Menu Intelligence Agent Starting (LangGraph + Gemini)...")
    print("="*70)
    print(f"Agent ID: menu-intelligence-agent-001")
    print(f"Framework: LangGraph")
    print(f"LLM: Google Gemini Flash Lite")
    print(f"Port: 9001")
    print(f"Menu items loaded: {len(MENU)}")
    print(f"Agent Card: http://localhost:9001/.well-known/agent-card.json")
    print("="*70)
    app.run(host='0.0.0.0', port=9001, debug=True)
