"""
Host Agent - Restaurant Ordering A2A System

Orchestrates communication between specialized agents.
Implements dynamic agent discovery and intelligent routing.
"""

from flask import Flask, jsonify, request
import requests
from datetime import datetime, time as dt_time
import re

app = Flask(__name__)

# Business hours
OPEN_TIME = dt_time(10, 0)   # 10:00 AM
CLOSE_TIME = dt_time(22, 0)  # 10:00 PM (22:00)


class HostAgent:
    def __init__(self):
        self.agents = {}
        self.discover_agents()
    
    def discover_agents(self):
        """A2A Protocol: Discover all agents via agent cards"""
        agent_urls = {
            "menu": "http://localhost:8001",
            "inventory": "http://localhost:8002",
            "pricing": "http://localhost:8003"
        }
        
        print("\n" + "="*60)
        print("🔍 A2A AGENT DISCOVERY")
        print("="*60)
        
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
                print(f"✓ Discovered: {card['name']} (ID: {card['agentId']})")
                print(f"  URL: {url}")
                print(f"  Skills: {len(card.get('skills', []))}")
            except Exception as e:
                print(f"✗ Could not discover {agent_type} agent at {url}")
                print(f"  Error: {str(e)}")
        
        print("="*60 + "\n")
    
    def is_open(self):
        """Check if restaurant is currently open"""
        now = datetime.now().time()
        return OPEN_TIME <= now <= CLOSE_TIME
    
    def detect_intent(self, message):
        """Detect user's intent from message"""
        msg_lower = message.lower()
        
        # Priority order: specific requests first
        if any(word in msg_lower for word in ['menu', 'show', 'display', 'list', 'what', 'available']):
            if any(word in msg_lower for word in ['vegan', 'vegetarian']):
                return 'show_menu_filtered'
            return 'show_menu'
        elif any(word in msg_lower for word in ['open', 'hours', 'closed', 'time']):
            return 'check_hours'
        elif any(word in msg_lower for word in ['want', 'order', 'get', 'buy', 'pizza', 'burger', 'coke']):
            return 'place_order'
        else:
            return 'place_order'  # Default to order processing
    
    def validate_order(self, message):
        """Validate order message"""
        if not message or len(message.strip()) < 2:
            return False, "Order message is too short"
        return True, None
    
    def extract_quantities(self, message, items):
        """Extract quantities from order message"""
        quantities = {}
        
        for item_id in items.keys():
            # Pattern: "2 pizzas" or "pizza x2" or just "pizza"
            patterns = [
                rf'(\d+)\s*(?:x\s*)?{item_id}',  # "2 pizza"
                rf'{item_id}\s*(?:x\s*)?(\d+)',  # "pizza 2"
                rf'(\d+)\s*(?:x\s*)?{items[item_id]["name"].lower()}',  # "2 margherita"
                rf'{items[item_id]["name"].lower()}\s*(?:x\s*)?(\d+)'   # "margherita 2"
            ]
            
            quantity = None
            for pattern in patterns:
                match = re.search(pattern, message.lower())
                if match:
                    quantity = int(match.group(1))
                    break
            
            if quantity is None:
                # If item mentioned but no quantity, default to 1
                if item_id in message.lower() or items[item_id]['name'].lower() in message.lower():
                    quantity = 1
            
            if quantity:
                quantities[item_id] = quantity
        
        return quantities
    
    def show_menu(self, dietary_filter=None):
        """Request menu from Menu Agent"""
        try:
            action = "show_menu"
            payload = {"action": action}
            if dietary_filter:
                payload["dietary_filter"] = dietary_filter
            
            response = requests.post(
                f"{self.agents['menu']['url']}/execute",
                json=payload,
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {
                "agentId": "host-agent-001",
                "result": {
                    "type": "error",
                    "message": f"Failed to fetch menu: {str(e)}"
                },
                "status": "error"
            }
    
    def process_order(self, message):
        """Main order processing pipeline - coordinates all agents"""
        
        print(f"\n[Host Agent] Processing order: {message}")
        
        # Step 1: Validate
        valid, error = self.validate_order(message)
        if not valid:
            return {
                "success": False,
                "error": error,
                "stage": "validation"
            }
        
        # Step 2: Check business hours
        if not self.is_open():
            return {
                "success": False,
                "error": "Restaurant is currently closed",
                "hours": f"{OPEN_TIME.strftime('%I:%M %p')} - {CLOSE_TIME.strftime('%I:%M %p')}",
                "stage": "hours_check"
            }
        
        # Step 3: Search menu items (Menu Agent)
        print("[Host Agent] → Calling Menu Agent to search items...")
        try:
            menu_response = requests.post(
                f"{self.agents['menu']['url']}/execute",
                json={"action": "search_item", "message": message},
                timeout=5
            ).json()
        except Exception as e:
            return {
                "success": False,
                "error": f"Menu agent error: {str(e)}",
                "stage": "menu_search"
            }
        
        if menu_response['result']['type'] == 'not_found':
            return {
                "success": False,
                "error": "Items not found on menu",
                "searched_for": menu_response['result']['searched_for'],
                "suggestions": menu_response['result'].get('suggestions', []),
                "stage": "menu_search"
            }
        
        items = menu_response['result']['items']
        print(f"[Host Agent] ✓ Found {len(items)} menu items")
        
        # Step 4: Extract quantities
        quantities = self.extract_quantities(message, items)
        if not quantities:
            return {
                "success": False,
                "error": "Could not determine quantities from order",
                "stage": "quantity_extraction"
            }
        
        print(f"[Host Agent] ✓ Extracted quantities: {quantities}")
        
        # Step 5: Check inventory (Inventory Agent)
        print("[Host Agent] → Calling Inventory Agent to check stock...")
        try:
            inventory_response = requests.post(
                f"{self.agents['inventory']['url']}/execute",
                json={"items": quantities, "action": "check_stock"},
                timeout=5
            ).json()
        except Exception as e:
            return {
                "success": False,
                "error": f"Inventory agent error: {str(e)}",
                "stage": "inventory_check"
            }
        
        if not inventory_response['result']['all_available']:
            unavailable_items = [
                {
                    "item": item_id,
                    "requested": details['requested'],
                    "available": details.get('in_stock', 0),
                    "suggestion": details.get('suggestion', 'Out of stock')
                }
                for item_id, details in inventory_response['result']['items'].items()
                if not details['available']
            ]
            return {
                "success": False,
                "error": "Some items are not available",
                "unavailable_items": unavailable_items,
                "stage": "inventory_check"
            }
        
        print(f"[Host Agent] ✓ All items available in stock")
        
        # Step 6: Calculate pricing (Pricing Agent)
        print("[Host Agent] → Calling Pricing Agent to calculate total...")
        pricing_items = {
            item_id: {
                "quantity": quantities[item_id],
                "price": items[item_id]['price'],
                "name": items[item_id]['name']
            }
            for item_id in quantities.keys()
        }
        
        try:
            pricing_response = requests.post(
                f"{self.agents['pricing']['url']}/execute",
                json={"items": pricing_items},
                timeout=5
            ).json()
        except Exception as e:
            return {
                "success": False,
                "error": f"Pricing agent error: {str(e)}",
                "stage": "pricing"
            }
        
        if not pricing_response['result']['valid']:
            return {
                "success": False,
                "error": pricing_response['result'].get('message', 'Pricing validation failed'),
                "details": pricing_response['result'],
                "stage": "pricing"
            }
        
        print(f"[Host Agent] ✓ Order total calculated: ${pricing_response['result']['total']}")
        
        # Step 7: Success - compile complete order
        return {
            "success": True,
            "items": items,
            "quantities": quantities,
            "pricing": pricing_response['result'],
            "inventory_warnings": inventory_response['result'].get('warnings', []),
            "agents_used": {
                "menu": self.agents['menu']['card']['name'],
                "inventory": self.agents['inventory']['card']['name'],
                "pricing": self.agents['pricing']['card']['name']
            }
        }


# Initialize host agent
host_agent = HostAgent()


@app.route('/order', methods=['POST'])
def order():
    """Main order endpoint"""
    data = request.json
    message = data.get('message', '')
    
    # Detect intent
    intent = host_agent.detect_intent(message)
    print(f"[Host Agent] Detected intent: {intent}")
    
    if intent == 'show_menu':
        result = host_agent.show_menu()
        return jsonify(result)
    
    elif intent == 'show_menu_filtered':
        # Extract dietary filter
        dietary = None
        if 'vegan' in message.lower():
            dietary = 'vegan'
        elif 'vegetarian' in message.lower():
            dietary = 'vegetarian'
        result = host_agent.show_menu(dietary_filter=dietary)
        return jsonify(result)
    
    elif intent == 'check_hours':
        is_open = host_agent.is_open()
        return jsonify({
            "open": is_open,
            "hours": f"{OPEN_TIME.strftime('%I:%M %p')} - {CLOSE_TIME.strftime('%I:%M %p')}",
            "status": "open" if is_open else "closed"
        })
    
    else:  # place_order
        result = host_agent.process_order(message)
        return jsonify(result)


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
        "discovered_agents": len(host_agent.agents),
        "is_open": host_agent.is_open()
    })


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🤖 HOST AGENT - Restaurant Ordering System")
    print("="*60)
    print(f"Agent ID: host-agent-001")
    print(f"Port: 8000")
    print(f"Business Hours: {OPEN_TIME.strftime('%I:%M %p')} - {CLOSE_TIME.strftime('%I:%M %p')}")
    print("="*60)
    app.run(host='0.0.0.0', port=8000, debug=True)
