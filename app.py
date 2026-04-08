"""
A2A Travel Planner - Streamlit UI

Multi-agent travel planning with Agent Cards architecture.
Demonstrates capability-based agent discovery and A2A communication.
"""

import streamlit as st
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go

# Load environment variables
load_dotenv()

# Import our agents and orchestrator
from orchestrator import AgentOrchestrator
from agents.weather_agent import WeatherIntelligenceAgent
from agents.planning_crew import PlanningCrewAgent

# Page configuration
st.set_page_config(
    page_title="A2A Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .agent-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .capability-badge {
        background-color: #1f77b4;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 0.3rem;
        font-size: 0.8rem;
        margin-right: 0.3rem;
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_system():
    """Initialize the agent system"""
    
    # Get API keys
    google_api_key = os.getenv("GOOGLE_API_KEY")
    weather_api_key = os.getenv("WEATHERAPI_KEY")
    
    if not google_api_key or not weather_api_key:
        st.error("⚠️ API keys not configured! Please set GOOGLE_API_KEY and WEATHERAPI_KEY in .env file")
        st.stop()
    
    # Create orchestrator
    orchestrator = AgentOrchestrator()
    
    # Create and register agents
    weather_agent = WeatherIntelligenceAgent(
        weather_api_key=weather_api_key,
        google_api_key=google_api_key
    )
    
    planning_agent = PlanningCrewAgent(
        google_api_key=google_api_key
    )
    
    # Register with orchestrator
    orchestrator.register_agent(weather_agent)
    orchestrator.register_agent(planning_agent)
    
    return orchestrator


# Initialize system
try:
    orchestrator = init_system()
except Exception as e:
    st.error(f"❌ System initialization failed: {str(e)}")
    st.stop()


# Sidebar: Agent Discovery Panel
with st.sidebar:
    st.markdown("### 🤖 Agent System")
    st.markdown("**Registered Agents:**")
    
    agents = orchestrator.discover_agents()
    
    for agent in agents:
        with st.expander(f"📋 {agent['name']}", expanded=False):
            st.markdown(f"**ID:** `{agent['id']}`")
            st.markdown(f"**Version:** {agent['version']}")
            st.markdown(f"**Status:** {agent['status']}")
            
            st.markdown("**Capabilities:**")
            for cap in agent['capabilities']:
                st.markdown(f"- `{cap}`")
            
            st.markdown(f"*{agent['description']}*")
    
    st.divider()
    
    # System status
    status = orchestrator.get_system_status()
    st.markdown("**System Status:**")
    st.metric("Active Agents", status['active_agents'])
    st.metric("Total Capabilities", len(status['capabilities']))
    
    st.divider()
    
    st.markdown("**About A2A:**")
    st.markdown("""
    This system uses **Agent Cards** for:
    - 🔍 Capability discovery
    - ✅ Schema validation
    - 🔄 Structured A2A handoff
    - 📝 Self-documentation
    """)


# Main UI
st.markdown('<div class="main-header">✈️ A2A Travel Planner</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Multi-Agent Travel Planning with Weather Intelligence</div>', unsafe_allow_html=True)

# Info box
st.markdown("""
<div class="info-box">
    <b>How it works:</b><br>
    1. <b>Weather Intelligence Agent</b> (LangGraph + Gemini) fetches and interprets weather<br>
    2. <b>Planning Crew Agent</b> (CrewAI + Gemini) creates weather-adaptive itinerary<br>
    3. Agents communicate via formal <b>Agent Cards</b> (A2A pattern)
</div>
""", unsafe_allow_html=True)

# Input Form
st.markdown("### 📝 Plan Your Trip")

col1, col2, col3 = st.columns(3)

with col1:
    destination = st.text_input(
        "🌍 Destination",
        value="Paris, France",
        help="Enter city name (e.g., 'Tokyo' or 'New York, USA')"
    )

with col2:
    start_date = st.date_input(
        "📅 Start Date",
        value=datetime.now() + timedelta(days=7),
        min_value=datetime.now()
    )

with col3:
    num_days = st.slider(
        "📆 Trip Duration",
        min_value=1,
        max_value=7,
        value=3,
        help="Number of days (1-7)"
    )

col4, col5 = st.columns(2)

with col4:
    budget = st.number_input(
        "💰 Budget (USD)",
        min_value=100,
        max_value=10000,
        value=1500,
        step=100,
        help="Total budget for the trip"
    )

with col5:
    st.markdown("<br>", unsafe_allow_html=True)
    plan_button = st.button("🚀 Plan My Trip", use_container_width=True, type="primary")

# Execute planning
if plan_button:
    
    if not destination:
        st.error("❌ Please enter a destination")
        st.stop()
    
    # Generate date list
    dates = [
        (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
        for i in range(num_days)
    ]
    
    # Show planning process
    st.markdown("---")
    st.markdown("### 🔄 Planning Process")
    
    # Progress tracking
    progress_container = st.container()
    result_container = st.container()
    
    with progress_container:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            # Step 1: Discovery
            status_text.text("🔍 Discovering agents...")
            progress_bar.progress(10)
            
            # Step 2: Weather Intelligence
            status_text.text("🌤️ Gathering weather intelligence with LangGraph + Gemini...")
            progress_bar.progress(30)
            
            # Step 3: Execute workflow
            result = orchestrator.plan_trip(destination, dates, budget)
            
            status_text.text("📋 Creating itinerary with CrewAI + Gemini...")
            progress_bar.progress(70)
            
            status_text.text("✅ Trip planned successfully!")
            progress_bar.progress(100)
            
            # Display Results
            with result_container:
                st.markdown("---")
                st.success("🎉 Your trip has been planned!")
                
                # Weather Intelligence Section
                st.markdown("### 🌤️ Weather Intelligence")
                
                weather = result["weather"]
                
                col1, col2, col3 = st.columns(3)
                col1.metric("Overall Suitability", weather["overall_suitability"].title())
                col2.metric("Destination", weather["destination"])
                col3.metric("Days Analyzed", len(weather["days"]))
                
                # Day-by-day weather
                st.markdown("#### 📅 Day-by-Day Forecast")
                
                for i, day in enumerate(weather["days"], 1):
                    with st.expander(f"**Day {i}** - {day['date']} - {day['condition']}", expanded=(i==1)):
                        col1, col2, col3 = st.columns(3)
                        
                        col1.metric("Temperature", f"{day['temperature_low']}°C - {day['temperature_high']}°C")
                        col2.metric("Rain Chance", f"{day['precipitation_chance']}%")
                        col3.metric("Wind Speed", f"{day['wind_speed']} km/h")
                        
                        if day.get('precipitation_mm'):
                            st.info(f"💧 Expected precipitation: {day['precipitation_mm']} mm")
                
                # Recommendations
                st.markdown("#### 💡 Weather Recommendations")
                for rec in weather["recommendations"]:
                    st.info(f"• {rec}")
                
                # Timing Advice
                if weather.get("timing_advice"):
                    st.markdown("#### ⏰ Best Timing")
                    timing_df = []
                    for activity, time in weather["timing_advice"].items():
                        timing_df.append({"Activity Type": activity.replace("_", " ").title(), "Best Time": time})
                    
                    if timing_df:
                        st.table(timing_df)
                
                # Weather Alerts
                if weather.get("weather_alerts"):
                    st.markdown("#### ⚠️ Weather Alerts")
                    for alert in weather["weather_alerts"]:
                        st.warning(alert)
                
                # Itinerary Section
                st.markdown("---")
                st.markdown("### 📋 Your Travel Itinerary")
                
                itinerary = result["itinerary"]
                
                col1, col2 = st.columns(2)
                col1.metric("Destination", itinerary["destination"])
                col2.metric("Trip Duration", f"{itinerary['total_days']} days")
                col1.metric("Budget", f"${result['budget']} USD")
                
                # Full itinerary
                st.markdown("#### 📝 Detailed Plan")
                st.markdown(itinerary["itinerary"])
                
                # Weather Adaptations
                if itinerary.get("weather_adaptations"):
                    st.markdown("#### 🌦️ Weather Adaptations Made")
                    for adaptation in itinerary["weather_adaptations"]:
                        st.success(f"✓ {adaptation}")
                
                # A2A Info
                st.markdown("---")
                st.markdown("### 🤝 A2A Communication")
                st.markdown("""
                <div class="success-box">
                    <b>Agent Collaboration:</b><br>
                    • Weather Agent ({weather_agent}) → Generated weather intelligence<br>
                    • Planning Crew ({planning_agent}) → Consumed intelligence via A2A<br>
                    • Structured handoff ensured weather-adaptive planning
                </div>
                """.format(
                    weather_agent=result["agents_used"]["weather"],
                    planning_agent=result["agents_used"]["planning"]
                ), unsafe_allow_html=True)
        
        except Exception as e:
            status_text.text("")
            progress_bar.empty()
            st.error(f"❌ Error during planning: {str(e)}")
            st.exception(e)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <b>A2A Travel Planner</b> | Powered by LangGraph, CrewAI & Google Gemini<br>
    Demonstrating Agent Cards pattern for proper A2A communication
</div>
""", unsafe_allow_html=True)
