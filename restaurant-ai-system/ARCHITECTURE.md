# 🏗️ System Architecture & Flow

## Overview

This system demonstrates **Agent-to-Agent (A2A) communication** using a host-agent pattern with dynamic routing based on user intent.

---

## 🔄 High-Level Flow

```
┌─────────────────────────────────────────────────────────────┐
│                         USER QUERY                          │
│         "Do you have 60 burgers available?"                 │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    HOST AGENT (Port 9000)                    │
│                   LangChain + Gemini LLM                     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 1. Intent Detection (Gemini)                         │  │
│  │    • Analyze query: "check_stock"                    │  │
│  │    • Extract items: ["burger"]                       │  │
│  │    • Extract quantity: 60                            │  │
│  │    • Confidence: 0.95                                │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ 2. Dynamic Routing                                   │  │
│  │    • Route to: Menu Agent + Inventory Agent          │  │
│  │    • Skip: Pricing Agent (not needed)                │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────┬────────────────────────────┬────────────────────┘
             │                            │
    ┌────────┘                            └────────┐
    │                                              │
    ▼                                              ▼
┌─────────────────────────────┐    ┌──────────────────────────────┐
│   MENU AGENT (Port 9001)    │    │ INVENTORY AGENT (Port 9002)  │
│   LangGraph + Gemini        │    │     CrewAI + Gemini          │
│                             │    │                              │
│  ┌──────────────────────┐  │    │  ┌───────────────────────┐  │
│  │ 1. Parse Intent      │  │    │  │ 1. Stock Checker      │  │
│  │    • Extract: burger │  │    │  │    • Check: 60 burger │  │
│  │ 2. Filter Menu       │  │    │  │    • Stock: 20 only   │  │
│  │    • Find Cheeseburger│ │    │  │ 2. Alternative Agent  │  │
│  │ 3. Recommend         │  │    │  │    • Suggest Veggie   │  │
│  │ 4. Format Response   │  │    │  │      Burger (10)      │  │
│  └──────────────────────┘  │    │  └───────────────────────┘  │
│                             │    │                              │
│  Returns:                   │    │  Returns:                    │
│  • Items: [Cheeseburger]   │    │  • Available: No (20/60)    │
│  • Price: $9.99            │    │  • AI Analysis              │
└─────────────┬───────────────┘    └──────────────┬───────────────┘
              │                                   │
              └───────────────┬───────────────────┘
                              │
                              ▼
                    ┌─────────────────────┐
                    │   RESPONSE MERGED   │
                    │   by Host Agent     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    USER INTERFACE   │
                    │   (Streamlit)       │
                    │                     │
                    │  • AI Analysis      │
                    │  • Stock Status     │
                    │  • Alternatives     │
                    └─────────────────────┘
```

---

## 🎯 Agent Responsibilities

### **Host Agent** (LangChain Router)
- **Role**: Intelligent coordinator and router
- **Responsibilities**:
  - Detect user intent using Gemini LLM
  - Extract entities (items, quantities)
  - Route to appropriate specialist agents
  - Merge responses from multiple agents
  - Maintain conversation context

### **Menu Agent** (LangGraph Workflow)
- **Role**: Menu intelligence and search
- **Responsibilities**:
  - Parse natural language queries
  - Search menu by keywords, category, dietary needs
  - Provide AI-powered recommendations
  - Handle fuzzy matching (e.g., "burger" → "Cheeseburger")
- **Workflow**: 4-node stateful graph
  1. Parse Intent
  2. Filter Menu
  3. Generate Recommendations
  4. Format Response

### **Inventory Agent** (CrewAI Multi-Agent)
- **Role**: Stock verification and alternatives
- **Responsibilities**:
  - Check real-time stock availability
  - Detect low stock warnings
  - Suggest alternatives when out of stock
  - Provide AI-generated analysis
- **Sub-Agents**:
  1. Stock Checker: Verifies availability
  2. Alternative Suggester: Recommends substitutes

### **Pricing Agent** (LangChain)
- **Role**: Price calculation and explanation
- **Responsibilities**:
  - Calculate order totals
  - Apply bulk discounts (5+ items: 10% off)
  - Add tax (8%)
  - Generate conversational pricing explanations
  - Validate minimum order ($5)

---

## 📊 Communication Flow by Intent

### **Intent: Show Menu**
```
User → Host Agent → Menu Agent → User
       (LangChain)   (LangGraph)
```

### **Intent: Check Stock**
```
User → Host Agent → Menu Agent → Host Agent
       (LangChain)   (LangGraph)      ↓
                                 Inventory Agent → User
                                   (CrewAI)
```

### **Intent: Calculate Price**
```
User → Host Agent → Menu Agent → Host Agent
       (LangChain)   (LangGraph)      ↓
                                 Pricing Agent → User
                                  (LangChain)
```

---

## 🔑 Key Features

### **1. Dynamic Routing (NOT Sequential)**
- Each query is analyzed independently
- Only needed agents are called
- No fixed pipeline or workflow
- True conversational multi-turn interaction

### **2. Multi-Framework Architecture**
- **LangChain**: Host routing + Pricing
- **LangGraph**: Menu workflow (stateful)
- **CrewAI**: Inventory collaboration (multi-agent)
- Demonstrates framework interoperability

### **3. Intelligent Error Handling**
- Graceful fallbacks for LLM failures
- User-friendly messages (no technical errors)
- AI-powered alternatives when items not found
- Quantity extraction with regex fallback

### **4. Natural Language Understanding**
- Gemini LLM for intent detection
- Handles variations: "burger", "cheese burger", "cheeseburger"
- Extracts quantities: "60 burgers" → burger: 60
- Context-aware recommendations

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **AI Model** | Google Gemini (Flash Lite) |
| **Routing Framework** | LangChain |
| **Workflow Engine** | LangGraph |
| **Multi-Agent Framework** | CrewAI |
| **Backend** | Flask (microservices) |
| **Frontend** | Streamlit |
| **Communication** | HTTP/JSON (A2A Protocol) |
| **Data** | JSON files (menu.json, inventory.json) |

---

## 📡 A2A Communication Protocol

Each agent exposes:

### **1. Agent Card Endpoint**
```
GET /.well-known/agent-card.json

Response:
{
  "agentId": "menu-intelligence-agent-001",
  "name": "Menu Intelligence Agent",
  "description": "...",
  "framework": "LangGraph",
  "llm": "Gemini Flash Lite",
  "skills": [...]
}
```

### **2. Execution Endpoint**
```
POST /execute

Request:
{
  "message": "user query" OR
  "items": {"item_id": quantity}
}

Response:
{
  "agentId": "...",
  "result": {...},
  "status": "completed"
}
```

### **3. Health Check**
```
GET /health

Response:
{
  "status": "healthy",
  "agent": "...",
  "framework": "..."
}
```

---

## 🚀 Scalability Considerations

### **Production Enhancements**
- **Service Discovery**: Replace hardcoded URLs with service registry
- **Load Balancing**: Distribute requests across agent replicas
- **Message Queue**: Use RabbitMQ/Kafka for async communication
- **Caching**: Redis for menu/inventory caching
- **Monitoring**: OpenTelemetry for tracing A2A calls
- **Authentication**: API keys or OAuth for agent-to-agent security

### **Current Design Benefits**
- ✅ Loose coupling (agents are independent)
- ✅ Technology flexibility (different frameworks)
- ✅ Horizontal scaling (add more agent instances)
- ✅ Fault tolerance (graceful degradation)
- ✅ Easy testing (mock individual agents)

---

## 📈 Performance Characteristics

| Operation | Agents Called | Avg Response Time |
|-----------|--------------|-------------------|
| Show Menu | 1 (Menu) | ~2-3 seconds |
| Check Stock | 2 (Menu + Inventory) | ~5-7 seconds |
| Calculate Price | 2 (Menu + Pricing) | ~4-6 seconds |

*Note: Response times include LLM inference (Gemini API calls)*

---

## 🔍 Example Trace

**Query**: "Do you have 60 burgers?"

```
1. [Host Agent] Receives query
2. [Host Agent] Calls Gemini LLM → Intent: "check_stock"
3. [Host Agent] Calls Gemini LLM → Extracted: {"burger": 60}
4. [Host Agent] → POST /execute to Menu Agent
5. [Menu Agent] LangGraph workflow:
   - Parse Intent → "burger"
   - Filter Menu → Found: Cheeseburger
   - Recommend → AI recommendation
6. [Host Agent] ← Returns: Cheeseburger ($9.99)
7. [Host Agent] → POST /execute to Inventory Agent (burger: 60)
8. [Inventory Agent] CrewAI crew:
   - Stock Checker → Only 20 available
   - Alternative Agent → Suggests Veggie Burger (10 available)
9. [Host Agent] ← Returns: Stock analysis
10. [Host Agent] → Merges responses
11. [User Interface] ← Displays results
```

**Total Time**: ~6 seconds  
**Agents Called**: 2 (Menu + Inventory)  
**LLM Calls**: 5 (1 Host routing, 2 Host extraction, 1 Menu, 1 Inventory)

---

## 📝 Summary

This architecture demonstrates a **production-ready A2A system** with:
- ✅ Dynamic routing based on intent
- ✅ Multi-framework collaboration
- ✅ Intelligent error handling
- ✅ Natural language understanding
- ✅ Scalable microservice design

Perfect for showcasing modern AI agent architectures to stakeholders!
