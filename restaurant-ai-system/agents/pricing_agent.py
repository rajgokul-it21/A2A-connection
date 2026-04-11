"""
Pricing Intelligence Agent - LangChain + Gemini

Uses LangChain conversational agent for intelligent price calculation.
Provides natural language explanations of pricing breakdown.
"""

from flask import Flask, jsonify, request
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import json
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Pricing configuration
TAX_RATE = float(os.getenv("TAX_RATE", "0.08"))
MIN_ORDER = float(os.getenv("MIN_ORDER", "10.00"))

DISCOUNTS = {
    "bulk": {
        "threshold": 5,
        "rate": 0.10,
        "description": "Bulk discount (5+ items)"
    }
}


class PricingIntelligenceAgent:
    """LangChain-based conversational pricing agent"""
    
    def __init__(self, google_api_key: str):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-flash-lite-latest",
            google_api_key=google_api_key,
            temperature=0.3
        )
    
    def calculate_price(self, items: dict) -> dict:
        """
        Calculate price with AI-powered conversational explanation
        
        Args:
            items: {item_id: {quantity, price, name}}
        
        Returns:
            Pricing breakdown with natural language explanation
        """
        
        # Calculate base pricing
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
            return {
                "valid": False,
                "reason": "minimum_not_met",
                "message": f"Order total ${subtotal:.2f} is below minimum ${MIN_ORDER:.2f}",
                "minimum_required": MIN_ORDER,
                "current_total": round(subtotal, 2),
                "shortfall": round(MIN_ORDER - subtotal, 2)
            }
        
        # Calculate discounts
        discount_amount = 0
        discounts_applied = []
        
        if total_items >= DISCOUNTS['bulk']['threshold']:
            bulk_discount = subtotal * DISCOUNTS['bulk']['rate']
            discount_amount += bulk_discount
            discounts_applied.append({
                "type": "bulk",
                "description": DISCOUNTS['bulk']['description'],
                "amount": round(bulk_discount, 2),
                "rate": f"{int(DISCOUNTS['bulk']['rate'] * 100)}%"
            })
        
        # Calculate tax and final total
        subtotal_after_discount = subtotal - discount_amount
        tax = subtotal_after_discount * TAX_RATE
        total = subtotal_after_discount + tax
        
        # Use Gemini to generate conversational explanation
        try:
            pricing_summary = self._generate_explanation(
                item_details, subtotal, discount_amount, 
                discounts_applied, tax, total
            )
        except Exception as e:
            print(f"[Pricing Agent] LLM error: {e}")
            pricing_summary = self._fallback_explanation(
                item_details, subtotal, discount_amount, tax, total
            )
        
        return {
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
            "savings": round(discount_amount, 2),
            "explanation": pricing_summary
        }
    
    def _generate_explanation(self, item_details, subtotal, discount, 
                            discounts_applied, tax, total) -> str:
        """Use Gemini to generate conversational pricing explanation"""
        
        items_text = "\n".join([
            f"- {item['name']} x{item['quantity']}: ${item['total']:.2f}"
            for item in item_details
        ])
        
        discounts_text = ""
        if discounts_applied:
            discounts_text = "\n".join([
                f"- {d['description']}: -{d['rate']} (${d['amount']:.2f})"
                for d in discounts_applied
            ])
        
        prompt = f"""You are a friendly restaurant pricing assistant. 
Explain this order's pricing breakdown in a conversational, helpful way.

Order:
{items_text}

Subtotal: ${subtotal:.2f}
{f'Discounts Applied:{discounts_text}' if discounts_text else 'No discounts applied'}
Tax (8%): ${tax:.2f}
Total: ${total:.2f}

Generate a 2-3 sentence friendly explanation. 
If discounts applied, congratulate them on savings!
Keep it warm and conversational."""
        
        response = self.llm.invoke([HumanMessage(content=prompt)])
        
        # Handle LangChain's new response format (list of dicts)
        content = response.content
        if isinstance(content, list):
            content = content[0]['text']
        
        return content
    
    def _fallback_explanation(self, item_details, subtotal, discount, tax, total) -> str:
        """Fallback explanation if LLM fails"""
        explanation = f"Your order total is ${total:.2f}. "
        
        if discount > 0:
            explanation += f"You saved ${discount:.2f} with our bulk discount! "
        
        explanation += f"This includes ${tax:.2f} in tax."
        return explanation


# Initialize agent
google_api_key = os.getenv("GOOGLE_API_KEY")
if not google_api_key:
    print("ERROR: GOOGLE_API_KEY not found in environment variables")
    exit(1)

pricing_agent = PricingIntelligenceAgent(google_api_key)


@app.route('/.well-known/agent-card.json')
def agent_card():
    """A2A Protocol: Agent Card Discovery"""
    return jsonify({
        "name": "Pricing Intelligence Agent",
        "agentId": "pricing-intelligence-agent-001",
        "description": "AI-powered price calculation using LangChain + Google Gemini",
        "framework": "LangChain",
        "llm": "Google Gemini Flash Lite",
        "url": "http://localhost:9003/",
        "version": "1.0.0",
        "capabilities": [
            "price_calculation",
            "discount_application",
            "order_validation"
        ],
        "skills": [
            {
                "id": "smart_pricing",
                "name": "Smart Price Calculation",
                "description": "Calculates totals with intelligent discount application",
                "capability": "price_calculation"
            },
            {
                "id": "conversational_explanation",
                "name": "Conversational Explanation",
                "description": "AI-generated natural language pricing explanations",
                "capability": "price_calculation"
            },
            {
                "id": "discount_intelligence",
                "name": "Discount Intelligence",
                "description": "Automatically applies best available discounts",
                "capability": "discount_application"
            }
        ],
        "protocolVersion": "0.3.0"
    })


@app.route('/execute', methods=['POST'])
def execute():
    """Main execution endpoint for A2A communication"""
    data = request.json
    items = data.get('items', {})
    
    print(f"[Pricing Intelligence Agent] Calculating price for {len(items)} items")
    
    try:
        result = pricing_agent.calculate_price(items)
        return jsonify({
            "agentId": "pricing-intelligence-agent-001",
            "result": result,
            "status": "completed",
            "framework": "LangChain",
            "llm_used": "Gemini Flash Lite"
        })
    except Exception as e:
        print(f"[Pricing Agent] Error: {e}")
        return jsonify({
            "agentId": "pricing-intelligence-agent-001",
            "result": {
                "valid": False,
                "message": str(e)
            },
            "status": "error"
        }), 500


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "agent": "pricing-intelligence-agent-001",
        "framework": "LangChain",
        "llm": "Gemini Flash Lite",
        "tax_rate": f"{int(TAX_RATE * 100)}%",
        "min_order": MIN_ORDER
    })


if __name__ == '__main__':
    print("="*70)
    print("💰 Pricing Intelligence Agent Starting (LangChain + Gemini)...")
    print("="*70)
    print(f"Agent ID: pricing-intelligence-agent-001")
    print(f"Framework: LangChain")
    print(f"LLM: Google Gemini Flash Lite")
    print(f"Port: 9003")
    print(f"Tax Rate: {int(TAX_RATE * 100)}%")
    print(f"Minimum Order: ${MIN_ORDER}")
    print(f"Agent Card: http://localhost:9003/.well-known/agent-card.json")
    print("="*70)
    app.run(host='0.0.0.0', port=9003, debug=True)
