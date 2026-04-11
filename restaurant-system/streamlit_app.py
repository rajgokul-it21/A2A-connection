"""
Restaurant Ordering System - Streamlit UI

Interactive web interface for the A2A Restaurant Ordering System.
Demonstrates agent discovery, dynamic routing, and real-time communication.
"""

import streamlit as st
import requests
import json

# Page configuration
st.set_page_config(
    page_title="Restaurant Ordering System",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B6B;
        margin-bottom: 0.5rem;
    }
    .agent-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #FF6B6B;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
</style>
""", unsafe_allow_html=True)

# Constants
HOST_AGENT_URL = "http://localhost:8000"


def discover_agents():
    """Discover all available agents"""
    try:
        response = requests.get(f"{HOST_AGENT_URL}/discover", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        st.error(f"Failed to discover agents: {str(e)}")
        return None


def check_host_health():
    """Check if host agent is running"""
    try:
        response = requests.get(f"{HOST_AGENT_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def send_order(message):
    """Send order to host agent"""
    try:
        response = requests.post(
            f"{HOST_AGENT_URL}/order",
            json={"message": message},
            timeout=10
        )
        return response.json()
    except Exception as e:
        return {"error": f"Failed to connect to host agent: {str(e)}"}


# Sidebar: System Status & Agent Discovery
with st.sidebar:
    st.markdown("### 🤖 A2A System Status")
    
    # Check host agent health
    if check_host_health():
        st.success("✓ Host Agent: Online")
        
        # Discover agents
        discovery = discover_agents()
        if discovery:
            st.markdown(f"**Discovered Agents:** {discovery['total']}")
            
            st.markdown("---")
            st.markdown("### 📋 Registered Agents")
            
            for agent_info in discovery.get('agents', []):
                card = agent_info['card']
                with st.expander(f"🔹 {card['name']}", expanded=False):
                    st.markdown(f"**ID:** `{card['agentId']}`")
                    st.markdown(f"**Version:** {card['version']}")
                    st.markdown(f"**URL:** {agent_info['url']}")
                    
                    st.markdown("**Skills:**")
                    for skill in card.get('skills', []):
                        st.markdown(f"- {skill['name']}")
                    
                    st.markdown(f"*{card['description']}*")
        else:
            st.warning("Could not discover agents")
    else:
        st.error("✗ Host Agent: Offline")
        st.markdown("""
        **To start the system:**
        ```bash
        cd restaurant-system
        # Terminal 1
        python agents/menu_agent.py
        
        # Terminal 2
        python agents/inventory_agent.py
        
        # Terminal 3
        python agents/pricing_agent.py
        
        # Terminal 4
        python agents/host_agent.py
        ```
        """)
    
    st.markdown("---")
    st.markdown("### 📖 About A2A")
    st.markdown("""
    This system demonstrates:
    - **Agent Discovery** via `.well-known/agent-card.json`
    - **Dynamic Routing** based on intent
    - **Microservice Architecture** (each agent is independent)
    - **HTTP-based Communication** between agents
    """)


# Main UI
st.markdown('<div class="main-header">🍕 Restaurant Ordering System</div>', unsafe_allow_html=True)
st.markdown("**Agent-to-Agent (A2A) Communication Demo**")

# Info box
st.markdown("""
<div class="info-box">
    <b>How it works:</b><br>
    1. <b>Host Agent</b> receives your order and detects intent<br>
    2. <b>Menu Agent</b> searches for items you requested<br>
    3. <b>Inventory Agent</b> checks stock availability<br>
    4. <b>Pricing Agent</b> calculates total with taxes & discounts<br>
    5. All agents communicate via HTTP using A2A protocol
</div>
""", unsafe_allow_html=True)

# Example queries
st.markdown("### 💬 Try These Examples:")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📋 Show Menu"):
        st.session_state.query = "show me the menu"
with col2:
    if st.button("🍕 Order Pizza"):
        st.session_state.query = "I want 2 pizzas and 1 coke"
with col3:
    if st.button("🕒 Check Hours"):
        st.session_state.query = "are you open?"

# Input area
st.markdown("### 🗨️ Your Order")
query = st.text_area(
    "What would you like to order?",
    value=st.session_state.get('query', ''),
    placeholder="Try: 'I want 2 pizzas and 1 coke' or 'show me the menu'",
    height=100,
    key="query_input"
)

order_button = st.button("🚀 Place Order", type="primary", use_container_width=True)

# Process order
if order_button and query:
    with st.spinner("Processing order through A2A system..."):
        result = send_order(query)
        
        st.markdown("---")
        
        # Check if it's a menu display
        if 'result' in result and result.get('result', {}).get('type') == 'full_menu':
            st.success("✅ Menu Retrieved")
            menu = result['result']['menu']
            
            for category, items in menu.items():
                st.markdown(f"### {category.upper()}")
                for item in items:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**{item['name']}**")
                        st.markdown(f"*{item['description']}*")
                        if item.get('dietary'):
                            badges = " ".join([f"`{d}`" for d in item['dietary']])
                            st.markdown(badges)
                    with col2:
                        st.markdown(f"### ${item['price']:.2f}")
        
        # Check if it's hours check
        elif 'hours' in result and 'open' in result:
            if result['open']:
                st.success(f"✅ We're Open! Hours: {result['hours']}")
            else:
                st.warning(f"⏰ We're Closed. Hours: {result['hours']}")
        
        # Check if it's an order
        elif 'success' in result:
            if result['success']:
                st.markdown("""
                <div class="success-box">
                    <h3>🎉 Order Confirmed!</h3>
                </div>
                """, unsafe_allow_html=True)
                
                # Display order details
                pricing = result['pricing']
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 📝 Order Items")
                    for item_detail in pricing['breakdown']:
                        st.markdown(f"- **{item_detail['name']}** x{item_detail['quantity']} = ${item_detail['total']:.2f}")
                
                with col2:
                    st.markdown("#### 💰 Price Breakdown")
                    st.markdown(f"- Subtotal: ${pricing['subtotal']:.2f}")
                    
                    if pricing.get('discounts_applied'):
                        for discount in pricing['discounts_applied']:
                            st.markdown(f"- {discount['description']}: -${discount['amount']:.2f}")
                    
                    st.markdown(f"- Tax ({pricing['tax_rate']}): ${pricing['tax']:.2f}")
                    st.markdown(f"**Total: ${pricing['total']:.2f}**")
                    
                    if pricing.get('savings', 0) > 0:
                        st.success(f"💵 You saved ${pricing['savings']:.2f}!")
                
                # Show A2A workflow
                st.markdown("#### 🔄 A2A Agent Workflow")
                agents_used = result.get('agents_used', {})
                st.markdown(f"""
                1. **{agents_used.get('menu', 'Menu Agent')}** → Found items
                2. **{agents_used.get('inventory', 'Inventory Agent')}** → Verified stock
                3. **{agents_used.get('pricing', 'Pricing Agent')}** → Calculated total
                """)
                
                # Warnings
                if result.get('inventory_warnings'):
                    st.warning("⚠️ " + ", ".join(result['inventory_warnings']))
            
            else:
                # Error
                st.markdown(f"""
                <div class="error-box">
                    <h4>❌ {result.get('error', 'Order Failed')}</h4>
                </div>
                """, unsafe_allow_html=True)
                
                stage = result.get('stage', 'unknown')
                st.markdown(f"**Failed at:** {stage}")
                
                # Show suggestions if available
                if 'suggestions' in result:
                    st.markdown("**Did you mean:**")
                    for suggestion in result['suggestions']:
                        st.markdown(f"- {suggestion}")
                
                # Show unavailable items if any
                if 'unavailable_items' in result:
                    st.markdown("**Unavailable Items:**")
                    for item in result['unavailable_items']:
                        st.markdown(f"- {item['item']}: {item['suggestion']}")
                
                # Show details if available
                if 'details' in result:
                    with st.expander("Show Details"):
                        st.json(result['details'])
        else:
            # Unknown response
            st.error("Unexpected response from system")
            st.json(result)

elif order_button and not query:
    st.warning("Please enter an order message")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <b>Restaurant A2A Ordering System</b> | Powered by Agent-to-Agent Protocol<br>
    Demonstrating microservice architecture with dynamic agent discovery
</div>
""", unsafe_allow_html=True)
