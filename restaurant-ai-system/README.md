# 🤖 AI-Powered Restaurant A2A System

A **production-grade multi-framework AI system** demonstrating true Agent-to-Agent (A2A) communication with **conversational multi-turn routing**. Each agent uses a different AI framework to showcase flexibility and real-world patterns.

---

## 🎯 **What Makes This Special?**

### **This is NOT Sequential!** ⭐

```
❌ OLD: Every request goes through ALL agents (sequential)
✅ NEW: Each question routes ONLY to needed agents (dynamic)

Conversation 1: "Show menu" → Menu Agent ONLY
Conversation 2: "Check stock" → Menu + Inventory
Conversation 3: "Calculate price" → Menu + Pricing

Each conversation is independent! True dynamic routing! 🔥
```

### **Multi-Framework AI Architecture** ⭐⭐

| Agent | Framework | AI Model | Purpose |
|-------|-----------|----------|---------|
| **Host Agent** | LangChain | Gemini | Intent detection & routing |
| **Menu Agent** | LangGraph | Gemini | Stateful menu search workflow |
| **Inventory Agent** | CrewAI | Gemini | Multi-agent stock collaboration |
| **Pricing Agent** | LangChain | Gemini | Conversational pricing |

**Each agent uses a DIFFERENT framework to show real-world flexibility!**

---

## 🏗️ **Architecture**

```
                    ┌─────────────────────────────┐
                    │      HOST AGENT             │
                    │   (LangChain + Gemini)      │
                    │                             │
                    │  • Intent Detection         │
                    │  • Dynamic Routing          │
                    │  • Conversation Context     │
                    └──────────────┬──────────────┘
                                   │
         ┌─────────────────────────┼─────────────────────────┐
         │                         │                         │
         ▼                         ▼                         ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  MENU AGENT     │     │ INVENTORY AGENT  │     │ PRICING AGENT   │
│  (LangGraph)    │     │   (CrewAI)       │     │  (LangChain)    │
│                 │     │                  │     │                 │
│ 4-Node Workflow │     │ 2 Collaborating  │     │  Conversational │
│ • Parse Intent  │     │ AI Agents:       │     │  Price Expert   │
│ • Filter Menu   │     │ • Stock Checker  │     │                 │
│ • Recommend     │     │ • Suggester      │     │ Natural Language│
│ • Format        │     │                  │     │ Explanations    │
└─────────────────┘     └──────────────────┘     └─────────────────┘
   Port 9001               Port 9002                Port 9003
```

---

## 🚀 **Quick Start**

### **1. Setup Environment**

```bash
cd restaurant-ai-system

# Copy environment file
cp .env.example .env

# Edit .env and add your Google API key
nano .env  # or use your preferred editor

# Add: GOOGLE_API_KEY=your_actual_api_key_here
```

### **2. Install Dependencies**

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install AI frameworks
pip install -r requirements.txt
```

### **3. Start All Agents**

```bash
./run_all.sh
```

This starts:
- Menu Agent (LangGraph) on port 9001
- Inventory Agent (CrewAI) on port 9002
- Pricing Agent (LangChain) on port 9003
- Host Agent (Router) on port 9000

### **4. Launch Streamlit UI**

```bash
# New terminal (keep agents running)
cd restaurant-ai-system
source venv/bin/activate
streamlit run streamlit_app.py
```

Open browser → `http://localhost:8501` 🎉

---

## 💬 **The 3 Conversation Pattern**

This system demonstrates **conversational multi-turn A2A** - each question independently routed:

### **Conversation 1: Menu Browsing** 📋

```
User: "Show me the menu"

Host Agent (LangChain):
  🧠 Gemini detects intent: "show_menu"
  🎯 Routes to: Menu Agent ONLY
  
Menu Agent (LangGraph):
  Node 1: Parse intent
  Node 2: Filter menu
  Node 3: Generate AI recommendations
  Node 4: Format response
  
Response: [Menu with AI-generated recommendations]
```

**Agents Called:** Menu Agent only  
**Frameworks Used:** LangGraph  
**LLM Calls:** 2 (intent detection + recommendations)

---

### **Conversation 2: Stock Check** 📦

```
User: "Do you have pizza in stock?"

Host Agent (LangChain):
  🧠 Gemini detects intent: "check_stock"
  🎯 Routes to: Menu Agent + Inventory Agent
  
Menu Agent (LangGraph):
  Finds "pizza" in menu → Returns item details
  
Inventory Agent (CrewAI):
  Sub-Agent 1 (Stock Checker): Checks inventory
  Sub-Agent 2 (Suggester): Suggests alternatives if needed
  Both collaborate via CrewAI's sequential process
  
Response: "Yes! 15 Margherita Pizzas available. 
          [AI Analysis from CrewAI collaboration]"
```

**Agents Called:** Menu Agent + Inventory Agent  
**Frameworks Used:** LangGraph + CrewAI  
**LLM Calls:** 3-4 (intent + menu search + 2 CrewAI agents)

---

### **Conversation 3: Price Calculation** 💰

```
User: "How much for 2 pizzas and 1 coke?"

Host Agent (LangChain):
  🧠 Gemini detects intent: "calculate_price"
  🎯 Routes to: Menu Agent + Pricing Agent
  
Menu Agent (LangGraph):
  Finds items: pizza, coke
  Extracts quantities: 2, 1
  
Pricing Agent (LangChain):
  Calculates: subtotal, discounts, tax, total
  🧠 Gemini generates conversational explanation
  
Response: "Your order total is $31.29! You're getting our bulk 
          discount (10% off) which saves you $2.90. That includes 
          $2.32 in tax. Great choice with the pizzas and coke!"
```

**Agents Called:** Menu Agent + Pricing Agent  
**Frameworks Used:** LangGraph + LangChain  
**LLM Calls:** 3 (intent + menu search + pricing explanation)

---

## 🎓 **Key Learning Points**

### **1. Dynamic Routing (Not Sequential!)**

```python
# The Host Agent decides at runtime which agents to call:

if intent == "show_menu":
    call_agent(menu_only)           # 1 agent

elif intent == "check_stock":
    call_agents([menu, inventory])  # 2 agents

elif intent == "calculate_price":
    call_agents([menu, pricing])    # Different 2 agents!
```

**User can ask in ANY order!** System adapts dynamically.

---

### **2. Multi-Framework Collaboration**

Each agent uses the BEST framework for its task:

- **LangGraph** (Menu): Stateful workflows with multiple steps
- **CrewAI** (Inventory): Multiple AI agents collaborating
- **LangChain** (Pricing): Conversational agent pattern
- **LangChain Router** (Host): Intent detection & routing

**All powered by the same LLM (Gemini) but different orchestration!**

---

### **3. True A2A Protocol**

```
✓ HTTP-based communication
✓ Agent Card discovery (.well-known/agent-card.json)
✓ Independent microservices (can deploy separately)
✓ Dynamic routing (LLM-driven decisions)
✓ Framework-agnostic (each agent uses different AI framework)
```

---

## 🧪 **Testing**

### **Test via Streamlit UI (Recommended)**

```bash
streamlit run streamlit_app.py
```

Try the 3 example buttons to see dynamic routing!

### **Test via CLI**

```bash
# Test 1: Show Menu
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "show me the menu"}' | jq

# Test 2: Check Stock
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "do you have 10 pizzas?"}' | jq

# Test 3: Calculate Price
curl -X POST http://localhost:9000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "how much for 2 pizzas and 1 coke?"}' | jq

# Test Agent Discovery
curl http://localhost:9000/discover | jq
```

---

## 📊 **Comparison: Simple vs AI-Powered**

| Feature | Simple (Flask) | AI-Powered (Multi-Framework) |
|---------|---------------|------------------------------|
| **Frameworks** | None | LangGraph + CrewAI + LangChain |
| **LLM** | No | Google Gemini Flash Lite |
| **Intent Detection** | Pattern matching | AI-powered (Gemini) |
| **Menu Search** | Keyword matching | Natural language understanding |
| **Stock Analysis** | Simple lookup | Multi-agent collaboration |
| **Price Explanation** | Basic text | Conversational AI explanation |
| **Cost per Query** | Free | ~$0.001-0.005 (Gemini free tier) |
| **Intelligence** | Rule-based | AI-powered |
| **Setup Complexity** | Low | Medium |
| **Demo Appeal** | Good | Excellent |

---

## 🎬 **Demo Script for Stakeholders (3 Minutes)**

**Opening:**
"Let me show you our AI-powered Agent-to-Agent communication system. Each agent uses a different AI framework, all communicating dynamically."

**Demo:**

1. **Show Sidebar:**
   "See these 3 agents? They discovered each other automatically via HTTP.
   - Menu Agent: LangGraph
   - Inventory Agent: CrewAI with 2 sub-agents
   - Pricing Agent: LangChain conversational"

2. **Conversation 1:**
   [Click "Show Menu"]
   "Notice: Only the Menu Agent was called. It used LangGraph's 4-node workflow.
   And see this? AI-generated recommendations from Gemini!"

3. **Conversation 2:**
   [Type: "Do you have 10 pizzas?"]
   "Watch the routing: Host Agent detected 'stock check' intent.
   Now it calls Menu Agent + Inventory Agent.
   CrewAI's 2 agents collaborate: Stock Checker + Alternative Suggester.
   See the AI analysis? That's CrewAI agents working together!"

4. **Conversation 3:**
   [Type: "How much for 2 pizzas and 1 coke?"]
   "Different routing! Now it calls Menu + Pricing.
   Look at this conversational explanation - that's Gemini being friendly.
   'You saved $2.90!' - AI understands savings!"

5. **Key Points:**
   "Notice three things:
   1. Each question routed DIFFERENTLY - not sequential!
   2. Three different AI frameworks working together
   3. Natural language understanding - no rigid commands
   
   This is how modern AI systems communicate in production."

---

## 🔧 **Extending the System**

### **Add a New AI Agent (Example: Delivery Agent)**

```python
# agents/delivery_agent.py
from flask import Flask, jsonify
from langchain_google_genai import ChatGoogleGenerativeAI

app = Flask(__name__)

@app.route('/.well-known/agent-card.json')
def agent_card():
    return jsonify({
        "name": "Delivery Intelligence Agent",
        "agentId": "delivery-agent-001",
        "framework": "LangChain",
        "url": "http://localhost:9004/"
    })

@app.route('/execute', methods=['POST'])
def execute():
    # AI-powered delivery time estimation
    pass

if __name__ == '__main__':
    app.run(port=9004)
```

**That's it!** Start the agent and it will be discovered automatically.

---

## 📁 **Project Structure**

```
restaurant-ai-system/
├── agents/
│   ├── menu_agent.py         # LangGraph + Gemini (4-node workflow)
│   ├── inventory_agent.py    # CrewAI + Gemini (2 sub-agents)
│   ├── pricing_agent.py      # LangChain + Gemini (conversational)
│   └── host_agent.py         # LangChain Router + Gemini
├── data/
│   ├── menu.json             # Menu items
│   └── inventory.json        # Stock levels
├── logs/                     # Agent logs
├── streamlit_app.py          # Web UI with conversation history
├── requirements.txt          # AI frameworks + dependencies
├── .env.example              # Environment template
├── run_all.sh               # Start all agents
├── stop_all.sh              # Stop all agents
└── README.md                # This file
```

---

## 🔐 **API Key Setup**

```bash
# 1. Get Google Gemini API Key (free tier)
# Visit: https://aistudio.google.com/app/apikey

# 2. Copy to .env
cp .env.example .env

# 3. Edit .env
GOOGLE_API_KEY=your_actual_api_key_here
```

---

## 🎯 **Use Cases Demonstrated**

### **1. Conversational AI** ✅
Multi-turn conversations with context awareness

### **2. Dynamic Routing** ✅
LLM decides which agents to call based on intent

### **3. Multi-Framework Integration** ✅
LangGraph + CrewAI + LangChain working together

### **4. Microservice A2A** ✅
HTTP-based agent communication

### **5. Agent Discovery** ✅
Runtime discovery via agent cards

---

## 📊 **System Metrics**

| Metric | Value |
|--------|-------|
| **Total Agents** | 4 (1 router + 3 specialists) |
| **AI Sub-Agents** | 6 (CrewAI has 2 internal agents) |
| **Frameworks** | 3 (LangGraph, CrewAI, LangChain) |
| **Lines of Code** | ~1,200 |
| **LLM Calls/Query** | 2-4 (depending on intent) |
| **Response Time** | 2-5 seconds (with LLM) |
| **Cost/Query** | ~$0.001-0.005 (Gemini free tier) |

---

## 🔍 **How Dynamic Routing Works**

### **The Magic: Intent Detection**

```python
# Host Agent uses Gemini to understand user intent

User: "Do you have pizza?"
  ↓
Gemini analyzes:
  "User is asking about availability"
  → Intent: check_stock
  → Needs: Menu Agent (find item) + Inventory Agent (check stock)
  ↓
Host Agent routes to BOTH agents
  ↓
Returns combined response
```

### **Examples:**

| User Query | Detected Intent | Agents Routed To | Why? |
|------------|----------------|------------------|------|
| "Show menu" | show_menu | Menu only | Just displaying menu |
| "Do you have pizza?" | check_stock | Menu + Inventory | Need to find + check stock |
| "How much for 2 pizzas?" | calculate_price | Menu + Pricing | Need prices + calculation |
| "Show vegan options" | show_menu | Menu only | Filtered menu display |
| "Are you open?" | check_hours | Host only | Simple time check |

---

## 🎓 **Framework Comparison in Action**

### **LangGraph (Menu Agent)**

```python
# Stateful workflow with multiple steps
workflow = StateGraph(MenuState)
workflow.add_node("parse_intent", ...)
workflow.add_node("filter_menu", ...)
workflow.add_node("generate_recommendations", ...)
workflow.add_node("format_response", ...)

# State flows through all nodes
result = workflow.invoke(initial_state)
```

**Best for:** Multi-step processes where state evolves

---

### **CrewAI (Inventory Agent)**

```python
# Multiple AI agents collaborating
stock_checker = Agent(role="Inventory Manager", ...)
suggester = Agent(role="Alternative Suggester", ...)

crew = Crew(
    agents=[stock_checker, suggester],
    tasks=[check_task, suggest_task],
    process=Process.sequential  # Agents work in sequence
)

# Agents collaborate to produce result
result = crew.kickoff(inputs={...})
```

**Best for:** Tasks requiring multiple AI perspectives

---

### **LangChain (Pricing Agent)**

```python
# Simple conversational agent
llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest")

# Direct LLM call with prompt
response = llm.invoke([
    HumanMessage(content="Explain this pricing...")
])

# Natural language output
return response.content
```

**Best for:** Conversational interactions, explanations

---

## 🔥 **What Makes This "Real A2A"**

### **✅ True A2A Characteristics:**

1. **HTTP-Based Communication**
   - Agents are separate microservices
   - Communicate via REST API calls
   - Not Python function calls!

2. **Dynamic Agent Discovery**
   - Agents expose `.well-known/agent-card.json`
   - Host discovers at startup
   - Can add agents without code changes

3. **Intelligent Routing**
   - LLM analyzes each query
   - Routes to appropriate specialists
   - NOT hardcoded paths!

4. **Independent Deployment**
   - Each agent can be:
     - Deployed separately
     - Scaled independently
     - Written in different languages
     - Updated without affecting others

5. **Framework Agnostic**
   - Menu Agent: LangGraph
   - Inventory Agent: CrewAI
   - Pricing Agent: LangChain
   - All work together via HTTP!

---

## 🎯 **Edge Cases Handled**

| Scenario | How Handled | Which Agents |
|----------|------------|--------------|
| Invalid item | AI suggests alternatives | Menu (LangGraph) |
| Out of stock | AI suggests substitutes | Inventory (CrewAI) |
| Misspelling | AI understands intent | Menu (LangGraph) |
| Ambiguous query | AI clarifies | Host (LangChain) |
| Restaurant closed | Host checks directly | Host only |
| Minimum order | AI explains shortfall | Pricing (LangChain) |

---

## 📈 **Production Considerations**

For production deployment, add:

1. **Authentication** - JWT tokens between agents
2. **Rate Limiting** - Prevent LLM quota exhaustion
3. **Caching** - Cache LLM responses for common queries
4. **Observability** - Trace agent-to-agent calls
5. **Circuit Breakers** - Fault tolerance if agent down
6. **Load Balancing** - Scale agents horizontally
7. **Cost Monitoring** - Track LLM API usage

---

## 🐛 **Troubleshooting**

### **Agents Won't Start**

```bash
# Check if ports are free
lsof -i :9000
lsof -i :9001
lsof -i :9002
lsof -i :9003

# Kill if needed
./stop_all.sh
```

### **API Key Issues**

```bash
# Verify .env file
cat .env | grep GOOGLE_API_KEY

# Test API key
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('GOOGLE_API_KEY'))"
```

### **LLM Errors**

```bash
# Check agent logs
tail -f logs/menu_agent.log
tail -f logs/inventory_agent.log
tail -f logs/pricing_agent.log
tail -f logs/host_agent.log
```

---

## 📚 **References**

- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [CrewAI Documentation](https://docs.crewai.com/)
- [LangChain Documentation](https://python.langchain.com/)
- [Google A2A Protocol](https://a2a-protocol.org/)
- [Gemini API Documentation](https://ai.google.dev/docs)

---

## 🎯 **Summary**

This project demonstrates:

✅ **Conversational Multi-Turn A2A** (not sequential!)  
✅ **Dynamic Intent-Based Routing** (Gemini-powered)  
✅ **Multi-Framework Architecture** (LangGraph + CrewAI + LangChain)  
✅ **Microservice Communication** (HTTP-based)  
✅ **Production-Ready Patterns** (discovery, routing, orchestration)  
✅ **AI-Powered Intelligence** (natural language understanding)

**Perfect for demonstrating:** How modern AI agents communicate in enterprise systems.

---

## 📄 **License**

MIT License - Free for learning and demonstration.

---

Made with 🤖 to demonstrate real-world A2A patterns with multiple AI frameworks.
