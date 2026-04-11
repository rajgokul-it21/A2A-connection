"""
Menu Agent - Restaurant Ordering A2A System

Handles menu display, item search, and dietary filtering.
Implements A2A protocol with agent card discovery.
"""

from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Load menu data
MENU_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'menu.json')
with open(MENU_FILE, 'r') as f:
    MENU = json.load(f)


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Menu Agent",
        "agentId": "menu-agent-001",
        "description": "Provides menu items, search, and filtering capabilities",
        "url": "http://localhost:8001/",
        "version": "1.0.0",
        "skills": [
            {
                "id": "show_menu",
                "name": "Show full menu",
                "description": "Returns complete menu organized by categories"
            },
            {
                "id": "search_item",
                "name": "Search for items",
                "description": "Find menu items by name or keyword"
            },
            {
                "id": "filter_dietary",
                "name": "Filter by dietary needs",
                "description": "Filter menu by dietary requirements (vegan, vegetarian)"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    action = data.get('action', 'search_item')
    message = data.get('message', '').lower()
    dietary_filter = data.get('dietary_filter', None)
    
    print(f"[Menu Agent] Received action: {action}, message: {message}")
    
    if action == 'show_menu':
        return handle_show_menu(dietary_filter)
    elif action == 'search_item':
        return handle_search_item(message)
    elif action == 'filter_dietary':
        return handle_dietary_filter(dietary_filter)
    else:
        return jsonify({
            "agentId": "menu-agent-001",
            "result": {
                "type": "error",
                "message": f"Unknown action: {action}"
            },
            "status": "error"
        })


def handle_show_menu(dietary_filter=None):
    """Return full menu organized by category"""
    categorized = {}
    
    for item in MENU.values():
        # Apply dietary filter if provided
        if dietary_filter and dietary_filter not in item.get('dietary', []):
            continue
        
        cat = item['category']
        if cat not in categorized:
            categorized[cat] = []
        categorized[cat].append(item)
    
    return jsonify({
        "agentId": "menu-agent-001",
        "result": {
            "type": "full_menu",
            "menu": categorized,
            "total_items": sum(len(items) for items in categorized.values())
        },
        "status": "completed"
    })


def handle_search_item(message):
    """Search for items by keyword"""
    if not message:
        return jsonify({
            "agentId": "menu-agent-001",
            "result": {
                "type": "error",
                "message": "No search query provided"
            },
            "status": "error"
        })
    
    results = {}
    keywords = message.split()
    
    # Fuzzy search through menu items
    for keyword in keywords:
        for item_id, item in MENU.items():
            # Check if keyword matches item ID or name
            if keyword in item_id or keyword in item['name'].lower():
                results[item_id] = item
    
    if not results:
        # No matches found - suggest alternatives
        suggestions = [item['name'] for item in list(MENU.values())[:3]]
        return jsonify({
            "agentId": "menu-agent-001",
            "result": {
                "type": "not_found",
                "searched_for": message,
                "suggestions": suggestions
            },
            "status": "completed"
        })
    
    return jsonify({
        "agentId": "menu-agent-001",
        "result": {
            "type": "items_found",
            "items": results,
            "count": len(results)
        },
        "status": "completed"
    })


def handle_dietary_filter(dietary_type):
    """Filter menu by dietary requirements"""
    if not dietary_type:
        return handle_show_menu()
    
    filtered = {}
    for item_id, item in MENU.items():
        if dietary_type.lower() in [d.lower() for d in item.get('dietary', [])]:
            filtered[item_id] = item
    
    return jsonify({
        "agentId": "menu-agent-001",
        "result": {
            "type": "filtered_menu",
            "dietary_filter": dietary_type,
            "items": filtered,
            "count": len(filtered)
        },
        "status": "completed"
    })


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent": "menu-agent-001",
        "items_in_menu": len(MENU)
    })


if __name__ == '__main__':
    print("="*60)
    print("🍕 Menu Agent Starting...")
    print("="*60)
    print(f"Agent ID: menu-agent-001")
    print(f"Port: 8001")
    print(f"Menu items loaded: {len(MENU)}")
    print(f"Agent Card: http://localhost:8001/.well-known/agent-card.json")
    print("="*60)
    app.run(host='0.0.0.0', port=8001, debug=True)
