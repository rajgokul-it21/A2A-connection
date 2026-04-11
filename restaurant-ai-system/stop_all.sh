#!/bin/bash

# Stop all AI-powered restaurant agents

echo "🛑 Stopping AI-Powered Restaurant A2A System..."
echo "============================================================"

if [ -f ".pids" ]; then
    echo "Stopping agents..."
    while read pid; do
        if ps -p $pid > /dev/null 2>&1; then
            echo "  Stopping PID $pid..."
            kill $pid
        fi
    done < .pids
    rm .pids
    echo "✓ All agents stopped"
else
    echo "No .pids file found. Attempting to stop by port..."
    
    for port in 9000 9001 9002 9003; do
        pid=$(lsof -ti:$port 2>/dev/null)
        if [ ! -z "$pid" ]; then
            echo "  Stopping process on port $port (PID: $pid)..."
            kill -9 $pid 2>/dev/null
        fi
    done
    
    echo "✓ Cleanup complete"
fi

echo "============================================================"
