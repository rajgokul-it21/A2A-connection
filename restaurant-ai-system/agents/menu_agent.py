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

Examples:
- "Show me the menu" → {{"intent_type": "show_all", "category": "all"}}
- "Do you have pizza?" → {{"intent_type": "search_specific", "item_keywords": ["pizza"]}}
- "Show vegan options" → {{"intent_type": "dietary_filter", "dietary_requirements": ["vegan"]}}
"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Parse JSON from response
            content = response.content
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            intent = json.loads(content.strip())
            state["intent"] = intent
            state["raw_menu"] = list(MENU.values())
            
        except Exception as e:
            print(f"[Menu Agent] Intent parsing error: {e}")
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
        
        # Filter by keywords
        if intent.get("item_keywords"):
            keywords = [k.lower() for k in intent["item_keywords"]]
            filtered = [
                item for item in filtered
                if any(kw in item["name"].lower() or kw in item["id"].lower() 
                      for kw in keywords)
            ]
        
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
        return state
    
    def _generate_recommendations(self, state: MenuState) -> MenuState:
        """Node 3: Use Gemini to generate smart recommendations"""
        
        if not state["filtered_items"]:
            state["recommendations"] = "No items found matching your criteria."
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
            state["recommendations"] = response.content
        except Exception as e:
            print(f"[Menu Agent] Recommendation error: {e}")
            state["recommendations"] = "Here are the items I found for you!"
        
        return state
    
    def _format_response(self, state: MenuState) -> MenuState:
        """Node 4: Format final response"""
        
        if not state["filtered_items"]:
            state["response"] = f"I couldn't find any items matching '{state['query']}'. Would you like to see our full menu?"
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
        "skills": [
            {
                "id": "intelligent_search",
                "name": "Intelligent Menu Search",
                "description": "Uses Gemini LLM to understand natural language queries"
            },
            {
                "id": "smart_recommendations",
                "name": "Smart Recommendations",
                "description": "AI-generated recommendations based on user preferences"
            },
            {
                "id": "dietary_filtering",
                "name": "Dietary Filtering",
                "description": "Filters menu by dietary requirements (vegan, vegetarian)"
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
