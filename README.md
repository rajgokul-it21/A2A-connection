# ✈️ A2A Travel Planner POC

> **Multi-Agent Travel Planning System with Agent Cards Architecture**

A proof-of-concept demonstrating proper Agent-to-Agent (A2A) communication using the Agent Cards pattern. This system showcases capability-based agent discovery, schema validation, and structured data exchange between LangGraph and CrewAI agents powered by Google Gemini.

![A2A Architecture](https://img.shields.io/badge/Architecture-Agent_Cards-blue)
![Python](https://img.shields.io/badge/Python-3.9+-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Latest-orange)
![CrewAI](https://img.shields.io/badge/CrewAI-Latest-red)
![Gemini](https://img.shields.io/badge/Gemini-1.5_Flash-purple)

---

## 🌟 What Makes This Special

### Proper A2A Architecture
This isn't just connecting two agents - it implements **industry-standard Agent Cards pattern** for:
- ✅ **Capability Discovery** - Find agents by what they can do, not hardcoded names
- ✅ **Schema Validation** - Automatic input/output validation with JSON Schema
- ✅ **Self-Documentation** - Agents declare their capabilities formally
- ✅ **Extensibility** - Add new agents without changing orchestrator

### Key Differentiators

| Feature | Simple Approach | This POC |
|---------|----------------|----------|
| Agent Communication | Direct function calls | Capability-based discovery |
| Validation | Manual checking | JSON Schema validation |
| Documentation | Code comments | Self-documenting agent cards |
| Extensibility | Hard to add agents | Register & discover dynamically |
| A2A Pattern | Basic | Industry-standard |

---

## 🏗️ Architecture

```mermaid
graph TB
    User[Streamlit UI] -->|Trip Request| Orchestrator[Agent Orchestrator]
    
    Orchestrator -->|1. Discovery| Registry[Agent Registry]
    
    subgraph cards [Agent Cards Layer]
        WeatherCard[Weather Agent Card]
        PlanningCard[Planning Crew Card]
    end
    
    Registry -->|Registered| WeatherCard
    Registry -->|Registered| PlanningCard
    
    Orchestrator -->|"2. Find: WEATHER_ANALYSIS"| WeatherAgent[LangGraph Agent]
    WeatherAgent -->|3. Weather Intelligence| WeatherIntel[Structured Output]
    
    WeatherIntel -->|"4. A2A Handoff"| Orchestrator
    Orchestrator -->|"5. Find: ITINERARY_PLANNING"| PlanningCrew[CrewAI Crew]
    
    subgraph crew [CrewAI Agents]
        ItineraryAgent[Itinerary Planner]
        BudgetAgent[Budget Optimizer]
    end
    
    PlanningCrew -->|Coordinates| crew
    crew -->|6. Final Plan| Result[Travel Itinerary]
    Result -->|Display| User
```

### Agent Cards Pattern

Each agent declares its capabilities through an **Agent Card**:

```python
class AgentCard:
    agent_id: str           # Unique identifier
    agent_name: str         # Human-readable name
    capabilities: List      # What the agent can do
    input_schema: Dict      # Expected input structure
    output_schema: Dict     # Output structure
    description: str        # Agent purpose
    requires_api_keys: List # Required credentials
    status: str            # Operational status
```

**Benefits:**
- Agents self-declare what they can do
- Orchestrator discovers agents dynamically
- Inputs/outputs are validated automatically
- System is self-documenting

---

## 🤖 Agents

### 1. Weather Intelligence Agent (LangGraph + Gemini)

**Capabilities:** `WEATHER_ANALYSIS`

**What it does:**
- Fetches real-time weather from WeatherAPI.com
- Interprets weather patterns using Gemini LLM
- Provides activity recommendations (rainy day → indoor)
- Suggests optimal timing (hot day → morning/evening)

**A2A Output:** Structured `WeatherIntelligence` object

### 2. Planning Crew Agent (CrewAI + Gemini)

**Capabilities:** `ITINERARY_PLANNING`, `BUDGET_OPTIMIZATION`

**Sub-agents:**
- **Itinerary Planner** - Creates weather-adaptive day plans
- **Budget Optimizer** - Ensures costs stay within budget

**A2A Input:** Consumes `WeatherIntelligence` from weather agent

**Output:** Detailed itinerary with cost breakdown

---

## 📁 Project Structure

```
A2A-connection/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py         # BaseAgent interface (all agents implement this)
│   ├── weather_agent.py      # LangGraph + Gemini weather agent
│   └── planning_crew.py      # CrewAI planning crew
├── utils/
│   ├── __init__.py
│   ├── agent_cards.py        # Agent Card definitions & enums
│   ├── schemas.py            # Pydantic models for data exchange
│   └── weather_api.py        # WeatherAPI.com client
├── orchestrator.py           # Agent discovery & coordination
├── app.py                    # Streamlit UI
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.9 or higher
- Google Gemini API key (free)
- WeatherAPI.com API key (free, 1M calls/month)

### Step 1: Clone Repository

```bash
git clone <your-repo-url>
cd A2A-connection
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Get API Keys

#### Google Gemini API Key (Free)
1. Visit: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your key

#### WeatherAPI.com Key (Free)
1. Visit: https://www.weatherapi.com/signup.aspx
2. Sign up for free account (1 million calls/month)
3. Copy your API key from dashboard

### Step 5: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
WEATHERAPI_KEY=your_weatherapi_key_here
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 💡 Usage

### Using the Web Interface

1. **View Agent System** - Check sidebar to see registered agents and capabilities
2. **Enter Trip Details**:
   - Destination (e.g., "Paris, France")
   - Start date
   - Trip duration (1-7 days)
   - Budget in USD
3. **Click "Plan My Trip"** - Watch the A2A workflow in action
4. **Review Results**:
   - Weather intelligence with recommendations
   - Day-by-day forecast
   - Weather-adaptive itinerary
   - Budget breakdown

### Understanding A2A Communication

The UI shows the agent discovery process:
```
[Step 1] Discovering Weather Analysis Agent...
✓ Found: Weather Intelligence Agent

[Step 2] Executing Weather Analysis...
✓ Weather intelligence gathered

[Step 3] Discovering Itinerary Planning Agent...
✓ Found: Travel Planning Crew

[Step 4] A2A Handoff: Weather → Planning...
✓ Itinerary created
```

---

## 🔧 Extending the System

### Adding a New Agent

Thanks to Agent Cards, adding new agents is simple:

```python
# 1. Define new capability
class AgentCapability(str, Enum):
    HOTEL_BOOKING = "hotel_booking"  # Add this

# 2. Create agent implementing BaseAgent
class HotelBookingAgent(BaseAgent):
    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            agent_id="hotel-booking-agent",
            agent_name="Hotel Booking Agent",
            capabilities=[AgentCapability.HOTEL_BOOKING],
            # ... rest of card
        )
    
    def execute(self, input_data: Dict) -> Dict:
        # Implementation
        pass

# 3. Register with orchestrator
hotel_agent = HotelBookingAgent()
orchestrator.register_agent(hotel_agent)

# That's it! The orchestrator can now discover it
```

---

## 🎯 What This Demonstrates

### For Interviews & Showcases

**Technical Skills:**
- ✅ Multi-agent system design
- ✅ LangGraph workflow orchestration
- ✅ CrewAI multi-agent coordination
- ✅ Schema-driven development (Pydantic)
- ✅ API integration (WeatherAPI.com)
- ✅ LLM integration (Google Gemini)
- ✅ Modern Python (type hints, abstract classes)

**Architectural Thinking:**
- ✅ Agent Cards pattern (self-documenting)
- ✅ Capability-based discovery
- ✅ Separation of concerns
- ✅ Extensible design
- ✅ Production patterns (validation, error handling)

**Resume Talking Point:**

> "Built a multi-agent travel planning system implementing the Agent Cards pattern for proper A2A communication. Agents self-declare capabilities enabling runtime discovery - the orchestrator finds agents by asking 'who can do WEATHER_ANALYSIS?' rather than hardcoding names. Implemented structured data exchange between a LangGraph weather intelligence agent and CrewAI planning crew, both powered by Google Gemini. Features JSON Schema validation, extensible architecture, and a Streamlit interface demonstrating the discovery process."

---

## 📊 Technologies Used

### Core AI Frameworks
- **LangGraph** - Workflow orchestration for weather agent
- **LangChain** - LLM integration foundation
- **CrewAI** - Multi-agent coordination for planning
- **Google Gemini 1.5 Flash** - LLM reasoning (free tier)

### Data & Validation
- **Pydantic** - Data modeling and validation
- **JSON Schema** - Schema validation
- **WeatherAPI.com** - Weather data (1M calls/month free)

### UI & Deployment
- **Streamlit** - Interactive web interface
- **Plotly** - Data visualization
- **python-dotenv** - Environment management

---

## 🎬 Demo Script (5 Minutes)

**Minute 1 - Introduce Concept**
- "This is an A2A travel planner using Agent Cards pattern"
- Show architecture diagram
- Explain: "Agents declare capabilities, orchestrator discovers them"

**Minute 2 - Show Agent Discovery**
- Open Streamlit app
- Show sidebar with registered agents
- Point out: "Each agent declares what it can do formally"

**Minute 3 - Live Demo**
- Enter: Paris, 3 days, $1500
- Click "Plan My Trip"
- Point out discovery steps in real-time

**Minute 4 - Show Results**
- Weather intelligence panel
- "Notice Day 2 has rain - see how itinerary adapts"
- Budget breakdown

**Minute 5 - Code Walkthrough**
- Show `agent_cards.py` - "Formal capability declarations"
- Show `orchestrator.py` - "find_agent_by_capability()"
- Show `weather_agent.py` - "Agent card implementation"

**Closing**: "This demonstrates production-thinking A2A architecture that's extensible and self-documenting"

---

## 🐛 Troubleshooting

### "API keys not configured"
- Check `.env` file exists
- Verify keys are correct (no quotes needed)
- Restart Streamlit after adding keys

### "No agent found with capability"
- Check agents are registered in `app.py`
- Verify agent's `get_agent_card()` declares the capability

### "Weather API error"
- Verify WeatherAPI.com key is valid
- Check you haven't exceeded free tier (1M calls/month)
- Try a different city name format

### "Gemini API error"
- Verify Google API key is correct
- Check Gemini API is enabled in your Google Cloud project
- Gemini 1.5 Flash is free tier - no billing needed

---

## 📝 License

MIT License - feel free to use for learning, portfolios, or interviews.

---

## 🙏 Acknowledgments

- **LangGraph** for workflow orchestration
- **CrewAI** for multi-agent framework
- **Google Gemini** for free LLM access
- **WeatherAPI.com** for generous free tier

---

## 📧 Contact

Built as a POC for demonstrating proper A2A communication patterns.

**For companies:** This showcases architectural thinking, not just coding. The Agent Cards pattern makes this system truly extensible and production-ready.

---

## 🔮 Future Enhancements

If extending this POC:

1. **Multi-city Support** - Add routing optimization agent
2. **Hotel Booking** - Add accommodation recommendation agent
3. **Restaurant Finder** - Add dining suggestion agent with cuisine preferences
4. **Flight Search** - Add flight comparison agent
5. **Real-time Updates** - Add alert system for weather changes
6. **User Preferences** - Add preference learning agent
7. **Cost Optimization** - Add price comparison across dates

All can be added by simply creating agents with appropriate capabilities and registering them!

---

<div align="center">

**Built with ❤️ to showcase proper A2A architecture**

[⬆ Back to Top](#-a2a-travel-planner-poc)

</div>
