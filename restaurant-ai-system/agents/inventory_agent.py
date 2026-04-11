"""
Inventory Intelligence Agent - CrewAI + Gemini

Uses CrewAI for multi-agent collaboration with Gemini LLM.
Stock Checker Agent + Alternative Suggester Agent work together.
"""

from flask import Flask, jsonify, request
from crewai import Crew, Agent, Task, Process
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Load inventory data
INVENTORY_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'inventory.json')
with open(INVENTORY_FILE, 'r') as f:
    INVENTORY = json.load(f)

# Load menu for alternative suggestions
MENU_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'menu.json')
with open(MENU_FILE, 'r') as f:
    MENU = json.load(f)


class InventoryIntelligenceAgent:
    """CrewAI-based inventory management with collaborative agents"""
    
    def __init__(self, google_api_key: str):
        os.environ["GOOGLE_API_KEY"] = google_api_key
        self.crew = self._build_crew()
    
    def _build_crew(self) -> Crew:
        """Build CrewAI crew with Stock Checker and Alternative Suggester"""
        
        # Agent 1: Stock Checker - Analyzes inventory
        stock_checker = Agent(
            role="Inventory Stock Checker",
            goal="Accurately check stock levels and provide detailed availability information",
            backstory="""You are a meticulous inventory manager with years of experience.
            You always check stock levels carefully and warn about low inventory.
            You understand that running out of popular items disappoints customers.""",
            llm="gemini/gemini-flash-lite-latest",
            verbose=True,
            allow_delegation=False
        )
        
        # Agent 2: Alternative Suggester - Suggests alternatives
        alternative_suggester = Agent(
            role="Alternative Suggestion Specialist",
            goal="Suggest helpful alternatives when items are low or unavailable",
            backstory="""You are a customer-focused assistant who always finds solutions.
            When items are out of stock, you suggest similar items that ARE available.
            You understand customer preferences and can recommend good alternatives.""",
            llm="gemini/gemini-flash-lite-latest",
            verbose=True,
            allow_delegation=False
        )
        
        # Task 1: Check stock availability
        check_task = Task(
            description="""Check stock availability for the requested items.

Request details:
{request_details}

Current Inventory:
{inventory_data}

Analyze:
1. Is the requested quantity available?
2. Current stock level
3. Is stock running low? (below threshold)
4. Any warnings needed?

Provide a detailed stock report.""",
            agent=stock_checker,
            expected_output="Detailed stock availability report with warnings"
        )
        
        # Task 2: Suggest alternatives if needed
        suggest_task = Task(
            description="""Based on the stock check results, provide alternatives if needed.

Stock Check Results:
{stock_results}

Available Menu Items:
{menu_data}

If stock is insufficient or unavailable:
1. Suggest similar items that ARE in stock
2. Explain why these are good alternatives
3. Provide encouragement to try something new

Be helpful and positive!""",
            agent=alternative_suggester,
            expected_output="Alternative suggestions with reasoning",
            context=[check_task]  # Depends on check_task output
        )
        
        return Crew(
            agents=[stock_checker, alternative_suggester],
            tasks=[check_task, suggest_task],
            process=Process.sequential,
            verbose=True,
            manager_llm="gemini/gemini-flash-lite-latest"
        )
    
    def check_stock(self, items_requested: dict) -> dict:
        """
        Check stock for requested items using CrewAI collaboration
        
        Args:
            items_requested: {item_id: quantity}
        
        Returns:
            Stock check results with alternatives
        """
        
        # Prepare data for crew
        request_details = "\n".join([
            f"- {item_id}: {qty} units requested"
            for item_id, qty in items_requested.items()
        ])
        
        inventory_summary = "\n".join([
            f"- {item_id}: {data['stock']} in stock (threshold: {data.get('low_stock_threshold', 5)})"
            for item_id, data in INVENTORY.items()
            if item_id in items_requested
        ])
        
        menu_summary = "\n".join([
            f"- {item['id']} ({item['name']}): {item['category']}, ${item['price']:.2f}"
            for item in MENU.values()
        ])
        
        # Manual stock check for structured data
        stock_results = {}
        all_available = True
        
        for item_id, qty_requested in items_requested.items():
            if item_id not in INVENTORY:
                stock_results[item_id] = {
                    "available": False,
                    "reason": "Item not tracked in inventory",
                    "stock": 0,
                    "requested": qty_requested
                }
                all_available = False
                continue
            
            item_stock = INVENTORY[item_id]
            available_qty = item_stock['stock'] - item_stock.get('reserved', 0)
            low_threshold = item_stock.get('low_stock_threshold', 5)
            
            is_available = available_qty >= qty_requested
            is_low_stock = available_qty <= low_threshold
            
            stock_results[item_id] = {
                "available": is_available,
                "stock": available_qty,
                "requested": qty_requested,
                "is_low_stock": is_low_stock,
                "warning": f"Only {available_qty} left!" if is_low_stock else None
            }
            
            if not is_available:
                all_available = False
        
        stock_results_text = json.dumps(stock_results, indent=2)
        
        try:
            # Run CrewAI collaboration
            result = self.crew.kickoff(inputs={
                "request_details": request_details,
                "inventory_data": inventory_summary,
                "stock_results": stock_results_text,
                "menu_data": menu_summary
            })
            
            # Combine structured data with AI insights
            return {
                "type": "stock_check",
                "all_available": all_available,
                "items": stock_results,
                "ai_analysis": str(result),
                "crew_agents_used": ["Stock Checker", "Alternative Suggester"]
            }
            
        except Exception as e:
            print(f"[Inventory Agent] CrewAI error: {e}")
            # Fallback to basic response
            return {
                "type": "stock_check",
                "all_available": all_available,
                "items": stock_results,
                "ai_analysis": "Stock check completed (AI analysis unavailable)",
                "error": str(e)
            }


# Initialize agent
google_api_key = os.getenv("GOOGLE_API_KEY")
if not google_api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment variables")
    exit(1)

inventory_agent = InventoryIntelligenceAgent(google_api_key)


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Inventory Intelligence Agent",
        "agentId": "inventory-intelligence-agent-001",
        "description": "AI-powered inventory management using CrewAI + Google Gemini",
        "framework": "CrewAI",
        "llm": "Google Gemini Flash Lite",
        "url": "http://localhost:9002/",
        "version": "1.0.0",
        "capabilities": [
            "stock_check",
            "availability_verification",
            "alternative_suggestions"
        ],
        "agents": [
            "Stock Checker Agent",
            "Alternative Suggester Agent"
        ],
        "skills": [
            {
                "id": "stock_checking",
                "name": "Intelligent Stock Checking",
                "description": "AI-powered stock analysis with warnings",
                "capability": "stock_check"
            },
            {
                "id": "alternative_suggestions",
                "name": "Alternative Suggestions",
                "description": "Smart alternatives when items are unavailable",
                "capability": "alternative_suggestions"
            },
            {
                "id": "multi_agent_collaboration",
                "name": "Multi-Agent Collaboration",
                "description": "Two AI agents collaborate to provide comprehensive answers",
                "capability": "availability_verification"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    items = data.get('items', {})  # {item_id: quantity}
    
    print(f"[Inventory Intelligence Agent] Checking stock for: {items}")
    
    try:
        result = inventory_agent.check_stock(items)
        return jsonify({
            "agentId": "inventory-intelligence-agent-001",
            "result": result,
            "status": "completed",
            "framework": "CrewAI",
            "llm_used": "Gemini Flash Lite",
            "agents_collaborated": 2
        })
    except Exception as e:
        print(f"[Inventory Agent] Error: {e}")
        return jsonify({
            "agentId": "inventory-intelligence-agent-001",
            "result": {
                "type": "error",
                "message": str(e)
            },
            "status": "error"
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    total_items = len(INVENTORY)
    low_stock = sum(
        1 for item in INVENTORY.values()
        if item['stock'] - item.get('reserved', 0) <= item.get('low_stock_threshold', 5)
    )
    
    return jsonify({
        "status": "healthy",
        "agent": "inventory-intelligence-agent-001",
        "framework": "CrewAI",
        "llm": "Gemini Flash Lite",
        "total_items": total_items,
        "low_stock_items": low_stock,
        "crew_agents": 2
    })


if __name__ == '__main__':
    print("="*70)
    print("📦 Inventory Intelligence Agent Starting (CrewAI + Gemini)...")
    print("="*70)
    print(f"Agent ID: inventory-intelligence-agent-001")
    print(f"Framework: CrewAI")
    print(f"LLM: Google Gemini Flash Lite")
    print(f"Port: 9002")
    print(f"Crew Agents: Stock Checker + Alternative Suggester")
    print(f"Tracking {len(INVENTORY)} items")
    print(f"Agent Card: http://localhost:9002/.well-known/agent-card.json")
    print("="*70)
    app.run(host='0.0.0.0', port=9002, debug=True)
