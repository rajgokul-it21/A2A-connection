"""
AI-Powered Restaurant Ordering System - Streamlit UI

Demonstrates conversational multi-turn A2A communication with:
- Dynamic intent detection (Gemini)
- Intelligent routing to specialist agents
- Multiple AI frameworks (LangGraph, CrewAI, LangChain)
"""

import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="AI Restaurant A2A System",
    page_icon="🤖",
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
    st.markdown("### 🤖 AI-Powered A2A System")
    
    if check_host_health():
        st.success("✓ Host Agent: Online (LangChain Router)")
        
        discovery = discover_agents()
        if discovery:
            st.markdown(f"**Discovered Agents:** {discovery['total']}")
            
            st.markdown("---")
            st.markdown("### 📋 AI Agents")
            
            for agent_info in discovery.get('agents', []):
                card = agent_info['card']
                framework = card.get('framework', 'Unknown')
                llm = card.get('llm', 'Unknown')
                
                # Framework badge color
                badge_class = {
                    'LangGraph': 'langgraph',
                    'CrewAI': 'crewai',
                    'LangChain': 'langchain'
                }.get(framework, 'langchain')
                
                with st.expander(f"🔹 {card['name']}", expanded=False):
                    st.markdown(f'<span class="agent-badge {badge_class}">{framework}</span>', 
                              unsafe_allow_html=True)
                    st.markdown(f"**LLM:** {llm}")
                    st.markdown(f"**ID:** `{card['agentId']}`")
                    st.markdown(f"**Port:** {agent_info['url'].split(':')[-1].rstrip('/')}")
                    
                    st.markdown("**AI Skills:**")
                    for skill in card.get('skills', []):
                        st.markdown(f"- {skill['name']}")
                    
                    if 'agents' in card:
                        st.markdown(f"**Sub-Agents:** {', '.join(card['agents'])}")
                    
                    st.markdown(f"*{card['description']}*")
    else:
        st.error("✗ Host Agent: Offline")
        st.code("""cd restaurant-ai-system
source venv/bin/activate
./run_all.sh""")
    
    st.markdown("---")
    st.markdown("### 🌟 Frameworks Used")
    st.markdown('<span class="agent-badge langgraph">LangGraph</span> Menu Agent', 
              unsafe_allow_html=True)
    st.markdown('<span class="agent-badge crewai">CrewAI</span> Inventory Agent', 
              unsafe_allow_html=True)
    st.markdown('<span class="agent-badge langchain">LangChain</span> Pricing Agent', 
              unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### 💡 About This Demo")
    st.markdown("""
    **Conversational Multi-Turn A2A:**
    - Each question routes independently
    - Gemini detects intent dynamically
    - Different agents for different questions
    - NOT sequential - truly dynamic!
    """)


# Main UI
st.markdown('<div class="main-header">🤖 AI-Powered Restaurant System</div>', 
           unsafe_allow_html=True)
st.markdown("**Multi-Framework A2A Communication with Dynamic Routing**")

# Info box
st.markdown("""
<div style="background: linear-gradient(120deg, #FF6B6B15 0%, #4ECDC415 100%); 
            border-left: 4px solid #4ECDC4; padding: 1rem; border-radius: 0.5rem; margin: 1rem 0;">
    <b>🎯 How Dynamic A2A Works:</b><br><br>
    <b>1. You ask ANY question</b> → Host Agent uses Gemini to detect intent<br>
    <b>2. Host routes dynamically</b> → Calls ONLY the agents needed<br>
    <b>3. Specialist agents respond</b> → Each using different AI frameworks<br>
    <b>4. You get intelligent answers</b> → Powered by Google Gemini<br><br>
    <b>This is NOT sequential</b> - each question independently routed! 🔥
</div>
""", unsafe_allow_html=True)

# Example conversations
st.markdown("### 💬 Try These 3 Example Conversations")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Conversation 1:**")
    if st.button("📋 Show Menu", use_container_width=True):
        st.session_state.query = "Show me the menu"

with col2:
    st.markdown("**Conversation 2:**")
    if st.button("📦 Check Stock", use_container_width=True):
        st.session_state.query = "Do you have pizza in stock?"

with col3:
    st.markdown("**Conversation 3:**")
    if st.button("💰 Calculate Price", use_container_width=True):
        st.session_state.query = "How much for 2 pizzas and 1 coke?"

# Custom query input
st.markdown("### 🗨️ Or Ask Your Own Question")
query = st.text_area(
    "What would you like to know?",
    value=st.session_state.get('query', ''),
    placeholder="Try: 'Show vegan options' or 'Do you have 10 burgers?' or 'How much for 3 items?'",
    height=100,
    key="query_input"
)

send_button = st.button("🚀 Send to AI System", type="primary", use_container_width=True)

# Process message
if send_button and query:
    with st.spinner("🧠 AI analyzing query and routing to agents..."):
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
            routing = result.get("routing_decision", {})
            
            # Show routing decision
            st.markdown("### 🧠 AI Routing Decision")
            st.markdown(f"""
<div class="routing-info">
    <b>Detected Intent:</b> {intent}<br>
    <b>Confidence:</b> {routing.get('confidence', 'N/A')}<br>
    <b>Reasoning:</b> {routing.get('reasoning', 'N/A')}<br>
    <b>Agents Called:</b> {', '.join(result.get('agents_called', []))}
</div>
""", unsafe_allow_html=True)
            
            # Show frameworks used
            if result.get("frameworks_used"):
                frameworks = result["frameworks_used"]
                badges = " ".join([
                    f'<span class="agent-badge {fw.lower()}">{fw}</span>'
                    for fw in frameworks
                ])
                st.markdown(f"**Frameworks:** {badges}", unsafe_allow_html=True)
            
            st.markdown("---")
            
            # Display results based on intent
            if intent == "show_menu":
                st.success("✅ Menu Retrieved (via LangGraph)")
                menu_result = result.get("result", {})
                
                if menu_result.get("type") == "menu_results":
                    items = menu_result.get("items", [])
                    recommendations = menu_result.get("recommendations", "")
                    
                    # Show AI recommendations first
                    if recommendations:
                        st.markdown("#### 🌟 AI Recommendations")
                        st.info(recommendations)
                    
                    # Show menu items
                    st.markdown(f"#### 📋 Menu Items ({len(items)} found)")
                    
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
                st.success("✅ Stock Check (via LangGraph + CrewAI)")
                
                inventory_result = result.get("inventory_results", {})
                items_checked = inventory_result.get("items", {})
                
                # Show AI analysis from CrewAI
                ai_analysis = inventory_result.get("ai_analysis", "")
                if ai_analysis:
                    st.markdown("#### 🤖 AI Stock Analysis (CrewAI Collaboration)")
                    st.info(ai_analysis)
                
                # Show stock details
                st.markdown("#### 📦 Stock Details")
                for item_id, stock_info in items_checked.items():
                    if stock_info['available']:
                        st.success(f"✓ {item_id.replace('_', ' ').title()}: {stock_info['stock']} available")
                        if stock_info.get('is_low_stock'):
                            st.warning(f"⚠️ {stock_info.get('warning', 'Low stock!')}")
                    else:
                        st.error(f"✗ {item_id.replace('_', ' ').title()}: Only {stock_info['stock']} available (requested {stock_info['requested']})")
            
            elif intent == "calculate_price":
                st.success("✅ Price Calculated (via LangGraph + LangChain)")
                
                pricing_result = result.get("pricing_results", {})
                
                if pricing_result.get("valid"):
                    # Show AI explanation
                    explanation = pricing_result.get("explanation", "")
                    if explanation:
                        st.markdown("#### 💬 AI Pricing Assistant Says:")
                        st.info(explanation)
                    
                    # Show breakdown
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("#### 📝 Order Items")
                        for item in pricing_result['breakdown']:
                            st.markdown(f"- **{item['name']}** x{item['quantity']} = ${item['total']:.2f}")
                    
                    with col2:
                        st.markdown("#### 💰 Price Breakdown")
                        st.markdown(f"- Subtotal: ${pricing_result['subtotal']:.2f}")
                        
                        if pricing_result.get('discounts_applied'):
                            for discount in pricing_result['discounts_applied']:
                                st.markdown(f"- {discount['description']}: -${discount['amount']:.2f}")
                        
                        st.markdown(f"- Tax ({pricing_result['tax_rate']}): ${pricing_result['tax']:.2f}")
                        st.markdown(f"**Total: ${pricing_result['total']:.2f}**")
                        
                        if pricing_result.get('savings', 0) > 0:
                            st.success(f"💵 You saved ${pricing_result['savings']:.2f}!")
                else:
                    st.error(f"❌ {pricing_result.get('message', 'Pricing validation failed')}")
            
            elif intent == "check_hours":
                if result.get("is_open"):
                    st.success(f"✅ {result.get('message')} Hours: {result.get('hours')}")
                else:
                    st.warning(f"⏰ {result.get('message')} Hours: {result.get('hours')}")
            
            # Show A2A Communication Flow
            st.markdown("---")
            st.markdown("### 🔄 A2A Communication Flow")
            
            agents_called = result.get("agents_called", [])
            st.markdown(f"""
<div class="conversation-box">
    <b>User Query:</b> "{query}"<br><br>
    <b>Intent Detected:</b> {intent} (by Gemini LLM)<br><br>
    <b>Agents Called:</b><br>
    {chr(10).join([f"  {i+1}. {agent}" for i, agent in enumerate(agents_called)])}
</div>
""", unsafe_allow_html=True)
            
        else:
            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
            
            with st.expander("Show Details"):
                st.json(result)

elif send_button and not query:
    st.warning("Please enter a message")

# Conversation History
if st.session_state.conversation_history:
    st.markdown("---")
    st.markdown("### 📜 Conversation History")
    
    for idx, conv in enumerate(reversed(st.session_state.conversation_history[-5:]), 1):
        with st.expander(f"{conv['timestamp']} - {conv['query'][:50]}...", expanded=(idx==1)):
            st.markdown(f"**Query:** {conv['query']}")
            st.markdown(f"**Intent:** {conv['result'].get('intent', 'unknown')}")
            st.markdown(f"**Agents:** {', '.join(conv['result'].get('agents_called', []))}")
            st.markdown(f"**Success:** {'✅' if conv['result'].get('success') else '❌'}")
    
    if st.button("🗑️ Clear History"):
        st.session_state.conversation_history = []
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 1rem;">
    <b>AI-Powered Restaurant A2A System</b><br>
    LangGraph + CrewAI + LangChain | Powered by Google Gemini<br>
    Demonstrating true dynamic multi-turn A2A communication
</div>
""", unsafe_allow_html=True)
