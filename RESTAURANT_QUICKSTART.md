# 🚀 Restaurant A2A System - Quick Start Guide

## What We Built

A **true Agent-to-Agent (A2A) communication system** with:
- ✅ 4 microservice agents communicating via HTTP
- ✅ Dynamic agent discovery (no hardcoding!)
- ✅ Complete edge case handling
- ✅ Beautiful Streamlit UI
- ✅ Simple, production-ready code (~400 lines)

---

## 🎯 Start in 3 Steps

### 1. Navigate to the project
```bash
cd restaurant-system
```

### 2. Install dependencies
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Start the system

**Option A: Automated (recommended)**
```bash
./run_all.sh
```

**Option B: Manual (4 separate terminals)**
```bash
# Terminal 1
python agents/menu_agent.py

# Terminal 2
python agents/inventory_agent.py

# Terminal 3
python agents/pricing_agent.py

# Terminal 4
python agents/host_agent.py
```

### 4. Launch the UI
```bash
# New terminal (keep agents running)
streamlit run streamlit_app.py
```

Open browser → `http://localhost:8501` 🎉

---

## 🧪 Try These Examples

In the Streamlit UI, try:

1. **"show me the menu"** → See all items organized by category
2. **"I want 2 pizzas and 1 coke"** → Complete order flow
3. **"are you open?"** → Check business hours
4. **"show vegan menu"** → Filtered dietary options
5. **"I want 20 pizzas"** → Out of stock handling

---

## 🔍 See A2A in Action

### Check Agent Discovery

```bash
# See all discovered agents
curl http://localhost:8000/discover | jq

# See individual agent cards
curl http://localhost:8001/.well-known/agent-card.json | jq
curl http://localhost:8002/.well-known/agent-card.json | jq
curl http://localhost:8003/.well-known/agent-card.json | jq
```

### Direct Agent Communication (CLI)

```bash
# Test Menu Agent directly
curl -X POST http://localhost:8001/execute \
  -H "Content-Type: application/json" \
  -d '{"action": "show_menu"}' | jq

# Test complete order flow
curl -X POST http://localhost:8000/order \
  -H "Content-Type: application/json" \
  -d '{"message": "I want 2 pizzas and 1 coke"}' | jq
```

---

## 🛑 Stop the System

```bash
# If using run_all.sh
./stop_all.sh

# Or manually
# Press Ctrl+C in each terminal
```

---

## 📊 Architecture Overview

```
Host Agent (8000)     ← Discovers & coordinates
    ↓ HTTP
Menu Agent (8001)     ← Item search
    ↓ HTTP
Inventory Agent (8002) ← Stock check
    ↓ HTTP
Pricing Agent (8003)  ← Calculate total
    ↓
Complete Order
```

**Key Point:** Each agent is **independent** - they can be:
- Deployed separately
- Scaled independently
- Written in different languages
- Updated without affecting others

---

## 🎓 What Makes This "True A2A"?

| Aspect | Old (Sequential) | New (A2A) |
|--------|-----------------|-----------|
| **Communication** | Function calls | HTTP requests |
| **Discovery** | Hardcoded names | Dynamic via agent cards |
| **Deployment** | Monolithic | Microservices |
| **Scalability** | All or nothing | Independent scaling |
| **Failure** | Entire system | Isolated to one agent |

---

## 📁 Project Files

```
restaurant-system/
├── agents/              ← 4 microservice agents
│   ├── menu_agent.py
│   ├── inventory_agent.py
│   ├── pricing_agent.py
│   └── host_agent.py
├── data/               ← Configuration files
│   ├── menu.json
│   └── inventory.json
├── streamlit_app.py    ← Web UI
├── requirements.txt    ← Dependencies (just Flask, Requests, Streamlit)
├── run_all.sh         ← Start script
├── stop_all.sh        ← Stop script
└── README.md          ← Full documentation
```

---

## 🎬 Demo Script for Stakeholders

**2-Minute Presentation:**

1. **Show agent discovery** (sidebar in UI) → "Agents found each other automatically!"
2. **Click "Show Menu"** → "Menu Agent returned this"
3. **Order "2 pizzas, 1 coke"** → Show the A2A workflow steps
4. **Highlight independence** → "Each agent is a separate service"
5. **Show extensibility** → "Add new agent = start new service, no code changes!"

**Key Message:** "This is how modern AI systems communicate in production."

---

## 🔧 Troubleshooting

### Agents won't start
```bash
# Check if ports are in use
lsof -i :8000
lsof -i :8001
lsof -i :8002
lsof -i :8003

# Kill existing processes
killall python
```

### Can't connect to agents
```bash
# Check if agents are running
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
```

### Streamlit issues
```bash
# Restart Streamlit
streamlit run streamlit_app.py --server.port 8501
```

---

## 📚 Next Steps

1. **Modify menu** → Edit `data/menu.json`
2. **Change prices** → Adjust in menu.json
3. **Add new agent** → See README.md "Extending the System"
4. **Customize UI** → Edit `streamlit_app.py`

---

## 🎯 Success Criteria

You'll know it's working when:
- ✅ All 4 agents show "healthy" in sidebar
- ✅ You can see the menu
- ✅ Orders process successfully
- ✅ You see the A2A workflow in action

---

**Questions?** Check `restaurant-system/README.md` for complete documentation.

**Ready to present?** You now have a working A2A system that clearly demonstrates modern agent communication patterns! 🎉
