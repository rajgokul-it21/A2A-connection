"""
Restaurant Ordering System - Streamlit UI

AI-powered intelligent assistant for menu browsing, stock checking, and pricing.
"""

import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Restaurant System",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(120deg, #FF6B6B 0%, #4ECDC4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .agent-badge {
        display: inline-block;
        padding: 0.3rem 0.6rem;
        border-radius: 0.3rem;
        font-weight: bold;
        margin: 0.2rem;
    }
    .langgraph { background-color: #4ECDC4; color: white; }
    .crewai { background-color: #FF6B6B; color: white; }
    .langchain { background-color: #95E1D3; color: black; }
    .conversation-box {
        background-color: #f8f9fa;
        border-left: 4px solid #4ECDC4;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0.3rem;
    }
    .routing-info {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 0.8rem;
        margin: 0.5rem 0;
        border-radius: 0.3rem;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

HOST_AGENT_URL = "http://localhost:9000"


def check_host_health():
    """Check if host agent is running"""
    try:
        response = requests.get(f"{HOST_AGENT_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def discover_agents():
    """Discover all available agents"""
    try:
        response = requests.get(f"{HOST_AGENT_URL}/discover", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def send_message(message):
    """Send message to host agent"""
    try:
        response = requests.post(
            f"{HOST_AGENT_URL}/chat",
            json={"message": message},
            timeout=15
        )
        return response.json()
    except Exception as e:
        return {"success": False, "error": f"Connection error: {str(e)}"}


# Initialize session state
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []


# Sidebar: System Status & Agent Discovery
with st.sidebar:
    st.markdown("### 🍽️ Restaurant System")
    
    if check_host_health():
        st.success("✓ System Online")
        
        discovery = discover_agents()
        if discovery:
            st.markdown(f"**Active Services:** {discovery['total']}")
    else:
        st.error("✗ System Offline")
        st.code("""cd restaurant-ai-system
source venv/bin/activate
./run_all.sh""")
    
    st.markdown("---")
    st.markdown("### 💡 What Can I Help You With?")
    st.markdown("""
    - 📋 Browse our menu
    - 📦 Check item availability  
    - 💰 Calculate order prices
    - ⏰ Check business hours
    """)


# Main UI
st.markdown('<div class="main-header">🍽️ Restaurant Ordering System</div>', 
           unsafe_allow_html=True)
st.markdown("**AI-Powered Intelligent Assistant**")

# Example conversations
st.markdown("### 💬 Quick Actions")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Show Menu", use_container_width=True):
        st.session_state.query = "Show me the menu"

with col2:
    if st.button("📦 Check Stock", use_container_width=True):
        st.session_state.query = "Do you have pizza in stock?"

with col3:
    if st.button("💰 Calculate Price", use_container_width=True):
        st.session_state.query = "How much for 2 pizzas and 1 coke?"

# Custom query input
st.markdown("### 🗨️ Ask a Question")
query = st.text_area(
    "What would you like to know?",
    value=st.session_state.get('query', ''),
    placeholder="e.g., 'Show vegan options', 'Do you have 10 burgers?', 'How much for 3 burgers and 2 cokes?'",
    height=100,
    key="query_input"
)

send_button = st.button("Send", type="primary", use_container_width=True)

# Process message
if send_button and query:
    with st.spinner("Processing your request..."):
        result = send_message(query)
        
        # Add to conversation history
        st.session_state.conversation_history.append({
            "query": query,
            "result": result,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
        
        st.markdown("---")
        
        if result.get("success"):
            intent = result.get("intent", "unknown")
            
            # Display results based on intent
            if intent == "show_menu":
                st.success("✅ Menu Retrieved")
                st.caption("🔧 Handled by: Menu Agent (LangGraph)")
                
                menu_result = result.get("result", {})
                
                if menu_result.get("type") == "menu_results":
                    items = menu_result.get("items", [])
                    recommendations = menu_result.get("recommendations", "")
                    
                    # Show AI recommendations first
                    if recommendations:
                        st.markdown("### 🌟 Recommendations")
                        st.info(recommendations)
                    
                    # Show menu items
                    st.markdown(f"### 📋 Menu ({len(items)} items)")
                    
                    categorized = menu_result.get("categorized", {})
                    for category, cat_items in categorized.items():
                        st.markdown(f"**{category.upper()}:**")
                        for item in cat_items:
                            col1, col2 = st.columns([3, 1])
                            with col1:
                                st.markdown(f"**{item['name']}**")
                                st.caption(item['description'])
                                if item.get('dietary'):
                                    badges = " ".join([f"`{d}`" for d in item['dietary']])
                                    st.markdown(badges)
                            with col2:
                                st.markdown(f"### ${item['price']:.2f}")
            
            elif intent == "check_stock":
                st.success("✅ Stock Check Complete")
                
                # Show which framework handled this
                st.caption("🔧 Handled by: Menu Agent (LangGraph) + Inventory Agent (CrewAI)")

                # Check if no items were found
                if result.get("no_items_found"):
                    menu_result = result.get("menu_results", {})
                    recommendations = menu_result.get("recommendations", "Item not found in our menu. Would you like to see our full menu?")
                    st.info(recommendations)
                else:
                    # Check if we have menu results first
                    menu_result = result.get("menu_results", {})
                    if menu_result.get("items_found", 0) == 0:
                        # No items found in menu
                        recommendations = menu_result.get("recommendations", "Item not found in menu")
                        st.info(recommendations)
                    else:
                        # Items found, show inventory check
                        inventory_result = result.get("inventory_results", {})
                    
                        # Ensure inventory_result is a dict
                        if not isinstance(inventory_result, dict):
                            st.error(f"❌ Unexpected inventory result format: {type(inventory_result)}")
                        else:
                            items_checked = inventory_result.get("items", {})

                            # Show AI analysis
                            ai_analysis = inventory_result.get("ai_analysis", "")
                            if ai_analysis:
                                st.markdown("### 📊 Analysis")
                                st.info(ai_analysis)
                            
                            # Show stock details
                            if items_checked:
                                st.markdown("### 📦 Stock Status")
                                for item_id, stock_info in items_checked.items():
                                    if isinstance(stock_info, dict):
                                        item_name = item_id.replace('_', ' ').title()
                                        requested_qty = stock_info.get('requested', 0)
                                        actual_stock = stock_info.get('stock', 0)
                                        
                                        if stock_info.get('available'):
                                            if requested_qty > 0:
                                                st.success(f"✓ **{item_name}**: {actual_stock} available (requested: {requested_qty})")
                                            else:
                                                st.success(f"✓ **{item_name}**: {actual_stock} available")
                                            if stock_info.get('is_low_stock'):
                                                st.warning(f"⚠️ {stock_info.get('warning', 'Low stock!')}")
                                        else:
                                            st.error(f"✗ **{item_name}**: Only {actual_stock} available (you requested: {requested_qty})")
                            else:
                                st.info("No stock information available")
            
            elif intent == "calculate_price":
                st.success("✅ Price Calculated")
                st.caption("🔧 Handled by: Menu Agent (LangGraph) + Pricing Agent (LangChain)")
                
                pricing_result = result.get("pricing_results", {})
                
                if pricing_result.get("valid"):
                    # Show AI explanation
                    explanation = pricing_result.get("explanation", "")
                    if explanation:
                        st.info(explanation)
                    
                    # Show breakdown
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📝 Order Items")
                        for item in pricing_result['breakdown']:
                            st.markdown(f"- **{item['name']}** x{item['quantity']} = ${item['total']:.2f}")
                    
                    with col2:
                        st.markdown("### 💰 Price Breakdown")
                        st.markdown(f"- Subtotal: ${pricing_result['subtotal']:.2f}")
                        
                        if pricing_result.get('discounts_applied'):
                            for discount in pricing_result['discounts_applied']:
                                st.markdown(f"- {discount['description']}: -${discount['amount']:.2f}")
                        
                        st.markdown(f"- Tax ({pricing_result['tax_rate']}): ${pricing_result['tax']:.2f}")
                        st.markdown(f"**Total: ${pricing_result['total']:.2f}**")
                        
                        if pricing_result.get('savings', 0) > 0:
                            st.success(f"💵 You saved ${pricing_result['savings']:.2f}!")
                else:
                    # Minimum order not met - show helpful message
                    st.warning(f"⚠️ {pricing_result.get('message', 'Pricing validation failed')}")
                    
                    # Show what they need to add
                    if pricing_result.get('reason') == 'minimum_not_met':
                        shortfall = pricing_result.get('shortfall', 0)
                        st.info(f"💡 **Tip**: Add ${shortfall:.2f} more to your order to meet our minimum. Try adding a side or drink!")
                        
                        # Show current total
                        current = pricing_result.get('current_total', 0)
                        minimum = pricing_result.get('minimum_required', 0)
                        st.markdown(f"**Current total**: ${current:.2f} / ${minimum:.2f} minimum")
            
            elif intent == "check_hours":
                if result.get("is_open"):
                    st.success(f"✅ {result.get('message')} Hours: {result.get('hours')}")
                else:
                    st.warning(f"⏰ {result.get('message')} Hours: {result.get('hours')}")
            
        else:
            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
            
            with st.expander("Show Details"):
                st.json(result)

elif send_button and not query:
    st.warning("Please enter a message")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <b>AI-Powered Restaurant System</b><br>
    Multi-Agent Architecture: LangGraph + CrewAI + LangChain<br>
    <small>Demonstrating dynamic A2A communication</small>
</div>
""", unsafe_allow_html=True)
