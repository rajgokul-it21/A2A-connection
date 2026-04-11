#!/bin/bash

# Restaurant A2A System - Start All Agents
# This script starts all microservice agents in separate terminals

echo "🍕 Starting Restaurant A2A Ordering System..."
echo "=============================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "🚀 Starting agents..."
echo "Note: Each agent will run in the background"
echo ""

# Start Menu Agent
echo "Starting Menu Agent (Port 8001)..."
python agents/menu_agent.py > logs/menu_agent.log 2>&1 &
MENU_PID=$!
echo "✓ Menu Agent PID: $MENU_PID"

# Wait a bit for agent to start
sleep 2

# Start Inventory Agent
echo "Starting Inventory Agent (Port 8002)..."
python agents/inventory_agent.py > logs/inventory_agent.log 2>&1 &
INVENTORY_PID=$!
echo "✓ Inventory Agent PID: $INVENTORY_PID"

sleep 2

# Start Pricing Agent
echo "Starting Pricing Agent (Port 8003)..."
python agents/pricing_agent.py > logs/pricing_agent.log 2>&1 &
PRICING_PID=$!
echo "✓ Pricing Agent PID: $PRICING_PID"

sleep 2

# Start Host Agent
echo "Starting Host Agent (Port 8000)..."
python agents/host_agent.py > logs/host_agent.log 2>&1 &
HOST_PID=$!
echo "✓ Host Agent PID: $HOST_PID"

sleep 3

echo ""
echo "=============================================="
echo "✅ All agents started successfully!"
echo "=============================================="
echo ""
echo "Agent Status:"
echo "  Menu Agent:      http://localhost:8001 (PID: $MENU_PID)"
echo "  Inventory Agent: http://localhost:8002 (PID: $INVENTORY_PID)"
echo "  Pricing Agent:   http://localhost:8003 (PID: $PRICING_PID)"
echo "  Host Agent:      http://localhost:8000 (PID: $HOST_PID)"
echo ""
echo "To start the UI:"
echo "  streamlit run streamlit_app.py"
echo ""
echo "To stop all agents:"
echo "  ./stop_all.sh"
echo ""
echo "Logs are in the logs/ directory"
echo "=============================================="

# Save PIDs to file for easy cleanup
echo "$MENU_PID" > .pids
echo "$INVENTORY_PID" >> .pids
echo "$PRICING_PID" >> .pids
echo "$HOST_PID" >> .pids
