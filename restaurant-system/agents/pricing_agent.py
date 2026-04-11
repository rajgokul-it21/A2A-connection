"""
Pricing Agent - Restaurant Ordering A2A System

Calculates order totals, applies discounts, and handles tax.
Implements A2A protocol with agent card discovery.
"""

from flask import Flask, jsonify, request

app = Flask(__name__)

# Pricing configuration
TAX_RATE = 0.08  # 8% tax
MIN_ORDER = 10.00  # Minimum order amount

DISCOUNTS = {
    "bulk": {
        "threshold": 5,  # 5+ total items
        "rate": 0.10,  # 10% off
        "description": "Bulk discount (5+ items)"
    },
    "first_time": {
        "code": "FIRST10",
        "rate": 0.10,  # 10% off
        "description": "First-time customer discount"
    }
}


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Pricing Agent",
        "agentId": "pricing-agent-001",
        "description": "Calculates order totals, taxes, and discounts",
        "url": "http://localhost:8003/",
        "version": "1.0.0",
        "skills": [
            {
                "id": "calculate_total",
                "name": "Calculate order total",
                "description": "Computes subtotal, tax, discounts, and final total"
            },
            {
                "id": "apply_discount",
                "name": "Apply discount codes",
                "description": "Validates and applies discount codes to orders"
            },
            {
                "id": "validate_minimum",
                "name": "Validate minimum order",
                "description": "Checks if order meets minimum amount requirement"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    items = data.get('items', {})  # {item_id: {quantity, price, name}}
    discount_code = data.get('discount_code', None)
    
    print(f"[Pricing Agent] Calculating total for {len(items)} items")
    
    return handle_calculate_total(items, discount_code)


def handle_calculate_total(items, discount_code=None):
    """Calculate complete order total with taxes and discounts"""
    
    if not items:
        return jsonify({
            "agentId": "pricing-agent-001",
            "result": {
                "valid": False,
                "reason": "empty_order",
                "message": "No items in order"
            },
            "status": "completed"
        })
    
    # Calculate subtotal and item details
    subtotal = 0
    total_items = 0
    item_details = []
    
    for item_id, details in items.items():
        qty = details['quantity']
        price = details['price']
        name = details.get('name', item_id)
        item_total = qty * price
        
        subtotal += item_total
        total_items += qty
        
        item_details.append({
            "item_id": item_id,
            "name": name,
            "quantity": qty,
            "unit_price": round(price, 2),
            "total": round(item_total, 2)
        })
    
    # Check minimum order
    if subtotal < MIN_ORDER:
        return jsonify({
            "agentId": "pricing-agent-001",
            "result": {
                "valid": False,
                "reason": "minimum_not_met",
                "message": f"Order total ${subtotal:.2f} is below minimum ${MIN_ORDER:.2f}",
                "minimum_required": MIN_ORDER,
                "current_total": round(subtotal, 2),
                "shortfall": round(MIN_ORDER - subtotal, 2)
            },
            "status": "completed"
        })
    
    # Apply discounts
    discount_amount = 0
    discounts_applied = []
    
    # Bulk discount (automatic)
    if total_items >= DISCOUNTS['bulk']['threshold']:
        bulk_discount = subtotal * DISCOUNTS['bulk']['rate']
        discount_amount += bulk_discount
        discounts_applied.append({
            "type": "bulk",
            "description": DISCOUNTS['bulk']['description'],
            "amount": round(bulk_discount, 2),
            "rate": f"{int(DISCOUNTS['bulk']['rate'] * 100)}%"
        })
    
    # Discount code (if provided)
    if discount_code and discount_code.upper() == DISCOUNTS['first_time']['code']:
        code_discount = subtotal * DISCOUNTS['first_time']['rate']
        discount_amount += code_discount
        discounts_applied.append({
            "type": "code",
            "code": discount_code.upper(),
            "description": DISCOUNTS['first_time']['description'],
            "amount": round(code_discount, 2),
            "rate": f"{int(DISCOUNTS['first_time']['rate'] * 100)}%"
        })
    
    # Calculate tax and final total
    subtotal_after_discount = subtotal - discount_amount
    tax = subtotal_after_discount * TAX_RATE
    total = subtotal_after_discount + tax
    
    return jsonify({
        "agentId": "pricing-agent-001",
        "result": {
            "valid": True,
            "breakdown": item_details,
            "subtotal": round(subtotal, 2),
            "total_items": total_items,
            "discount": round(discount_amount, 2),
            "discounts_applied": discounts_applied,
            "subtotal_after_discount": round(subtotal_after_discount, 2),
            "tax": round(tax, 2),
            "tax_rate": f"{int(TAX_RATE * 100)}%",
            "total": round(total, 2),
            "savings": round(discount_amount, 2) if discount_amount > 0 else 0
        },
        "status": "completed"
    })


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent": "pricing-agent-001",
        "tax_rate": f"{int(TAX_RATE * 100)}%",
        "min_order": MIN_ORDER
    })


if __name__ == '__main__':
    print("="*60)
    print("💰 Pricing Agent Starting...")
    print("="*60)
    print(f"Agent ID: pricing-agent-001")
    print(f"Port: 8003")
    print(f"Tax Rate: {int(TAX_RATE * 100)}%")
    print(f"Minimum Order: ${MIN_ORDER}")
    print(f"Agent Card: http://localhost:8003/.well-known/agent-card.json")
    print("="*60)
    app.run(host='0.0.0.0', port=8003, debug=True)
