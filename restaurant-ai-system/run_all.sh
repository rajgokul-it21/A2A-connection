#!/bin/bash

# AI-Powered Restaurant A2A System - Start All Agents
# Starts all microservice agents with AI frameworks

echo "🤖 Starting AI-Powered Restaurant A2A System..."
echo "============================================================"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check .env file
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from example..."
    cp .env.example .env
    echo "❗ Please edit .env and add your GOOGLE_API_KEY"
    echo "   Then run this script again."
    exit 1
fi

# Check API key
if ! grep -q "GOOGLE_API_KEY=your_google" .env; then
    echo "✓ .env file configured"
else
    echo "❗ Please configure GOOGLE_API_KEY in .env file"
    exit 1
fi

# Setup virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install dependencies
echo "📦 Installing AI dependencies (this may take a moment)..."
pip install -q -r requirements.txt

# Create logs directory
mkdir -p logs

echo ""
echo "🚀 Starting AI agents with multiple frameworks..."
echo ""

# Start Menu Agent (LangGraph)
echo "Starting Menu Agent (LangGraph + Gemini) on Port 9001..."
python agents/menu_agent.py > logs/menu_agent.log 2>&1 &
MENU_PID=$!
echo "✓ Menu Agent PID: $MENU_PID (LangGraph)"
sleep 3

# Start Inventory Agent (CrewAI)
echo "Starting Inventory Agent (CrewAI + Gemini) on Port 9002..."
python agents/inventory_agent.py > logs/inventory_agent.log 2>&1 &
INVENTORY_PID=$!
echo "✓ Inventory Agent PID: $INVENTORY_PID (CrewAI)"
sleep 3

# Start Pricing Agent (LangChain)
echo "Starting Pricing Agent (LangChain + Gemini) on Port 9003..."
python agents/pricing_agent.py > logs/pricing_agent.log 2>&1 &
PRICING_PID=$!
echo "✓ Pricing Agent PID: $PRICING_PID (LangChain)"
sleep 3

# Start Host Agent (LangChain Router)
echo "Starting Host Agent (LangChain Router + Gemini) on Port 9000..."
python agents/host_agent.py > logs/host_agent.log 2>&1 &
HOST_PID=$!
echo "✓ Host Agent PID: $HOST_PID (LangChain Router)"
sleep 4

echo ""
echo "============================================================"
echo "✅ AI-Powered A2A System Started Successfully!"
echo "============================================================"
echo ""
echo "Agent Status:"
echo "  Menu Agent (LangGraph):     http://localhost:9001 (PID: $MENU_PID)"
echo "  Inventory Agent (CrewAI):   http://localhost:9002 (PID: $INVENTORY_PID)"
echo "  Pricing Agent (LangChain):  http://localhost:9003 (PID: $PRICING_PID)"
echo "  Host Agent (Router):        http://localhost:9000 (PID: $HOST_PID)"
echo ""
echo "AI Models:"
echo "  All agents using: Google Gemini Flash Lite"
echo ""
echo "To start the Streamlit UI:"
echo "  streamlit run streamlit_app.py"
echo ""
echo "To test the system:"
echo "  curl -X POST http://localhost:9000/chat \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"message\": \"show me the menu\"}'"
echo ""
echo "To stop all agents:"
echo "  ./stop_all.sh"
echo ""
echo "Logs:"
echo "  Menu Agent:      logs/menu_agent.log"
echo "  Inventory Agent: logs/inventory_agent.log"
echo "  Pricing Agent:   logs/pricing_agent.log"
echo "  Host Agent:      logs/host_agent.log"
echo "============================================================"

# Save PIDs for cleanup
echo "$MENU_PID" > .pids
echo "$INVENTORY_PID" >> .pids
echo "$PRICING_PID" >> .pids
echo "$HOST_PID" >> .pids
