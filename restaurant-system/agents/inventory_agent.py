"""
Inventory Agent - Restaurant Ordering A2A System

Manages stock availability and inventory checks.
Implements A2A protocol with agent card discovery.
"""

from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Load inventory data
INVENTORY_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'inventory.json')
with open(INVENTORY_FILE, 'r') as f:
    INVENTORY = json.load(f)


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Inventory Agent",
        "agentId": "inventory-agent-001",
        "description": "Checks stock availability and manages inventory",
        "url": "http://localhost:8002/",
        "version": "1.0.0",
        "skills": [
            {
                "id": "check_stock",
                "name": "Check item availability",
                "description": "Verifies if requested quantities are available in stock"
            },
            {
                "id": "reserve_items",
                "name": "Reserve items for order",
                "description": "Temporarily reserves items to prevent overselling"
            },
            {
                "id": "get_stock_levels",
                "name": "Get current stock levels",
                "description": "Returns current inventory levels for all items"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    items = data.get('items', {})  # {item_id: quantity}
    action = data.get('action', 'check_stock')
    
    print(f"[Inventory Agent] Checking stock for: {items}")
    
    if action == 'check_stock':
        return handle_stock_check(items)
    elif action == 'get_stock_levels':
        return handle_get_stock_levels()
    else:
        return jsonify({
            "agentId": "inventory-agent-001",
            "result": {
                "type": "error",
                "message": f"Unknown action: {action}"
            },
            "status": "error"
        })


def handle_stock_check(items):
    """Check if requested items are available"""
    if not items:
        return jsonify({
            "agentId": "inventory-agent-001",
            "result": {
                "type": "error",
                "message": "No items provided for stock check"
            },
            "status": "error"
        })
    
    results = {}
    all_available = True
    warnings = []
    
    for item_id, quantity in items.items():
        if item_id not in INVENTORY:
            results[item_id] = {
                "available": False,
                "reason": "item_not_tracked",
                "in_stock": 0,
                "requested": quantity
            }
            all_available = False
            continue
        
        stock_info = INVENTORY[item_id]
        stock = stock_info['stock']
        reserved = stock_info.get('reserved', 0)
        available_qty = stock - reserved
        low_stock_threshold = stock_info.get('low_stock_threshold', 5)
        
        if available_qty >= quantity:
            # Item is available
            results[item_id] = {
                "available": True,
                "requested": quantity,
                "in_stock": available_qty
            }
            
            # Check for low stock warning
            if available_qty - quantity <= low_stock_threshold:
                warnings.append(f"{item_id}: Running low on stock after this order")
        else:
            # Insufficient stock
            results[item_id] = {
                "available": False,
                "requested": quantity,
                "in_stock": available_qty,
                "suggestion": f"Maximum available: {available_qty}",
                "shortfall": quantity - available_qty
            }
            all_available = False
    
    return jsonify({
        "agentId": "inventory-agent-001",
        "result": {
            "type": "stock_check",
            "all_available": all_available,
            "items": results,
            "warnings": warnings
        },
        "status": "completed"
    })


def handle_get_stock_levels():
    """Return current stock levels for all items"""
    stock_summary = {}
    
    for item_id, stock_info in INVENTORY.items():
        available = stock_info['stock'] - stock_info.get('reserved', 0)
        stock_summary[item_id] = {
            "total_stock": stock_info['stock'],
            "available": available,
            "reserved": stock_info.get('reserved', 0),
            "status": "low" if available <= stock_info.get('low_stock_threshold', 5) else "ok"
        }
    
    return jsonify({
        "agentId": "inventory-agent-001",
        "result": {
            "type": "stock_levels",
            "items": stock_summary
        },
        "status": "completed"
    })


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    total_items = len(INVENTORY)
    low_stock = sum(1 for item in INVENTORY.values() 
                    if item['stock'] - item.get('reserved', 0) <= item.get('low_stock_threshold', 5))
    
    return jsonify({
        "status": "healthy",
        "agent": "inventory-agent-001",
        "total_items": total_items,
        "low_stock_items": low_stock
    })


if __name__ == '__main__':
    print("="*60)
    print("📦 Inventory Agent Starting...")
    print("="*60)
    print(f"Agent ID: inventory-agent-001")
    print(f"Port: 8002")
    print(f"Tracking {len(INVENTORY)} items")
    print(f"Agent Card: http://localhost:8002/.well-known/agent-card.json")
    print("="*60)
    app.run(host='0.0.0.0', port=8002, debug=True)
