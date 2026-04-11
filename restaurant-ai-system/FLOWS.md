# 🔄 A2A Communication Flows

This document shows the **three main conversation flows** in our restaurant A2A system.

---

## Flow 1: Show Menu 📋

**User Query**: *"Show me the menu"* or *"What vegan options do you have?"*

```
┌─────────────┐
│   👤 User   │
│  (Streamlit)│
└──────┬──────┘
       │ "Show me the menu"
       ▼
┌─────────────────────────┐
│   🤖 Host Agent         │
│   (LangChain Router)    │
│   Port 9000             │
│                         │
│  • Detect: show_menu    │
│  • Route: Menu only     │
└──────────┬──────────────┘
           │
           │ **A2A**
           │ HTTP/JSON
           ▼
    ┌──────────────────┐
    │  📋 Menu Agent   │
    │  (LangGraph)     │
    │  Port 9001       │
    │                  │
    │  • Search items  │
    │  • AI recommend  │
    └────────┬─────────┘
             │
             │ Response
             ▼
    ┌──────────────────┐
    │   👤 User        │
    │  (Streamlit)     │
    │                  │
    │  ✅ Menu items   │
    │  🌟 AI suggest   │
    └──────────────────┘
```

**Agents Called**: 1 (Menu Agent only)  
**Frameworks**: LangGraph  
**Response Time**: ~2-3 seconds

---

## Flow 2: Check Stock 📦

**User Query**: *"Do you have 60 burgers available?"* or *"Is pizza in stock?"*

```
┌─────────────┐
│   👤 User   │
│  (Streamlit)│
└──────┬──────┘
       │ "Do you have 60 burgers?"
       ▼
┌──────────────────────────────────┐
│   🤖 Host Agent                  │
│   (LangChain Router)             │
│   Port 9000                      │
│                                  │
│  • Detect: check_stock           │
│  • Extract: burger × 60          │
│  • Route: Menu + Inventory       │
└────────┬─────────────────────────┘
         │
         ├─────────────┐
         │             │
         │ **A2A**     │ **A2A**
         │ HTTP/JSON   │ HTTP/JSON
         ▼             ▼
  ┌──────────────┐   ┌─────────────────────┐
  │📋 Menu Agent │   │ 📦 Inventory Agent  │
  │ (LangGraph)  │   │    (CrewAI)         │
  │ Port 9001    │   │    Port 9002        │
  │              │   │                     │
  │ • Find item  │   │ • Stock Checker     │
  │ • Get price  │   │ • Alternative Agent │
  └──────┬───────┘   └──────┬──────────────┘
         │                  │
         │ Cheeseburger     │ 20/60 available
         │ $9.99            │ + AI suggestions
         │                  │
         └────────┬─────────┘
                  │
                  │ Merge responses
                  ▼
         ┌──────────────────┐
         │   🤖 Host Agent  │
         └────────┬─────────┘
                  │
                  │ Combined result
                  ▼
         ┌──────────────────────┐
         │   👤 User            │
         │  (Streamlit)         │
         │                      │
         │  ✗ Only 20 available │
         │  💡 AI alternatives  │
         └──────────────────────┘
```

**Agents Called**: 2 (Menu + Inventory)  
**Frameworks**: LangGraph + CrewAI  
**Response Time**: ~5-7 seconds

---

## Flow 3: Calculate Price 💰

**User Query**: *"How much for 3 burgers and 2 cokes?"* or *"Calculate order total"*

```
┌─────────────┐
│   👤 User   │
│  (Streamlit)│
└──────┬──────┘
       │ "How much for 3 burgers and 2 cokes?"
       ▼
┌──────────────────────────────────────┐
│   🤖 Host Agent                      │
│   (LangChain Router)                 │
│   Port 9000                          │
│                                      │
│  • Detect: calculate_price           │
│  • Extract: burger×3, coke×2         │
│  • Route: Menu + Pricing             │
└────────┬─────────────────────────────┘
         │
         ├─────────────┐
         │             │
         │ **A2A**     │ **A2A**
         │ HTTP/JSON   │ HTTP/JSON
         ▼             ▼
  ┌──────────────┐   ┌─────────────────────┐
  │📋 Menu Agent │   │ 💰 Pricing Agent    │
  │ (LangGraph)  │   │   (LangChain)       │
  │ Port 9001    │   │   Port 9003         │
  │              │   │                     │
  │ • Find items │   │ • Calculate total   │
  │ • Get prices │   │ • Apply discounts   │
  └──────┬───────┘   │ • Add tax (8%)      │
         │           │ • AI explanation    │
         │           └──────┬──────────────┘
         │                  │
         │ Items + Prices   │ Total + breakdown
         │                  │
         └────────┬─────────┘
                  │
                  │ Merge responses
                  ▼
         ┌──────────────────┐
         │   🤖 Host Agent  │
         └────────┬─────────┘
                  │
                  │ Combined result
                  ▼
         ┌──────────────────────┐
         │   👤 User            │
         │  (Streamlit)         │
         │                      │
         │  📝 Order items      │
         │  💰 $35.81 total     │
         │  💬 AI explanation   │
         └──────────────────────┘
```

**Agents Called**: 2 (Menu + Pricing)  
**Frameworks**: LangGraph + LangChain  
**Response Time**: ~4-6 seconds

---

## 🔑 Key A2A Concepts

### **Client Agent (Host Agent)**
- **Role**: User-facing coordinator
- **Responsibilities**:
  - Receives user queries
  - Detects intent using LLM
  - Routes to appropriate remote agents
  - Merges multiple agent responses
  - Returns unified result to user

### **A2A Communication**
- **Protocol**: HTTP/JSON (RESTful)
- **Format**: Structured requests and responses
- **Discovery**: Agent Card endpoints
- **Endpoints**:
  - `GET /.well-known/agent-card.json` - Agent metadata
  - `POST /execute` - Process requests
  - `GET /health` - Health check

### **Remote Agents (Specialist Agents)**
- **Menu Agent (LangGraph)**: Menu intelligence
- **Inventory Agent (CrewAI)**: Stock checking
- **Pricing Agent (LangChain)**: Price calculation

---

## 📊 Comparison Table

| Flow | User Query Example | Agents Used | Frameworks | Response Time |
|------|-------------------|-------------|------------|---------------|
| **Show Menu** | "Show vegan options" | Menu (1) | LangGraph | ~2-3s |
| **Check Stock** | "Is 60 burger available?" | Menu + Inventory (2) | LangGraph + CrewAI | ~5-7s |
| **Calculate Price** | "How much for 3 burger?" | Menu + Pricing (2) | LangGraph + LangChain | ~4-6s |

---

## 🎯 Why This is "True A2A"

### ❌ **NOT Sequential** (Old Pattern)
```
Every request → Agent 1 → Agent 2 → Agent 3
(Always same path, regardless of query)
```

### ✅ **Dynamic A2A** (Our Pattern)
```
Request 1: "Show menu"
  → Host → Menu → User

Request 2: "Check stock"  
  → Host → Menu + Inventory → User

Request 3: "Calculate price"
  → Host → Menu + Pricing → User
```

**Each query takes a different path based on intent!**

---

## 🔄 Agent Discovery Flow

Before any queries are processed:

```
┌─────────────────────┐
│   🤖 Host Agent     │
│   (Startup)         │
└──────────┬──────────┘
           │
           │ Discover all agents
           │
     ┌─────┼─────┬─────────┐
     │     │     │         │
     ▼     ▼     ▼         ▼
  ┌────┐ ┌────┐ ┌────┐
  │ 📋 │ │ 📦 │ │ 💰 │  GET /.well-known/agent-card.json
  │Menu│ │Inv │ │Pri │
  └──┬─┘ └──┬─┘ └──┬─┘
     │      │      │
     │ Card │ Card │ Card
     └──────┼──────┘
            │
            ▼
   ┌──────────────────┐
   │  Agent Registry  │
   │                  │
   │  • Menu: 9001    │
   │  • Inventory: 02 │
   │  • Pricing: 9003 │
   └──────────────────┘
```

**Result**: Host Agent knows all available agents and their capabilities!

---

## 🚀 Real-World Example

**Complete User Journey**:

1. **User**: "Show me the menu"
   - Flow 1 (Menu only)
   - Result: Full menu with 8 items

2. **User**: "Do you have pizza?"
   - Flow 2 (Menu + Inventory)
   - Result: Yes, 15 available

3. **User**: "How much for 2 pizzas and 1 coke?"
   - Flow 3 (Menu + Pricing)
   - Result: $33.96 total

**Each question independently routed to the right agents!**

---

## 💡 Benefits of This Architecture

1. **🎯 Efficient**: Only calls agents that are needed
2. **⚡ Fast**: Parallel agent calls when possible
3. **🔧 Flexible**: Easy to add new agents
4. **🛡️ Resilient**: One agent failure doesn't break others
5. **📈 Scalable**: Each agent can scale independently
6. **🔍 Testable**: Mock individual agents easily

---

## 📝 Summary

This A2A system demonstrates **true dynamic routing** where:
- ✅ User queries are analyzed in real-time
- ✅ Intent determines which agents are called
- ✅ Multiple agents can collaborate on complex queries
- ✅ Each conversation is independent (not sequential)
- ✅ System is efficient, scalable, and production-ready

Perfect for demonstrating modern AI agent architectures! 🎯
