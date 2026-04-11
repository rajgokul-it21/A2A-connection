#!/bin/bash

# Restaurant A2A System - Stop All Agents

echo "🛑 Stopping Restaurant A2A Ordering System..."
echo "=============================================="

if [ -f ".pids" ]; then
    while read pid; do
        if ps -p $pid > /dev/null 2>&1; then
            echo "Stopping process $pid..."
            kill $pid
        fi
    done < .pids
    rm .pids
    echo "✓ All agents stopped"
else
    echo "No running agents found (no .pids file)"
    echo "Trying to kill by port..."
    
    # Try to kill by port
    lsof -ti:8000 | xargs kill -9 2>/dev/null
    lsof -ti:8001 | xargs kill -9 2>/dev/null
    lsof -ti:8002 | xargs kill -9 2>/dev/null
    lsof -ti:8003 | xargs kill -9 2>/dev/null
    
    echo "✓ Cleanup complete"
fi

echo "=============================================="
