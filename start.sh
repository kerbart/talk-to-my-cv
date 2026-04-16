#!/bin/bash
# CV Builder - Start backend + frontend
# Usage: ./start.sh [backend_port] [frontend_port]
# Defaults: backend=4242, frontend=5173

cd "$(dirname "$0")"

BACK_PORT=${1:-${PORT:-4242}}
FRONT_PORT=${2:-${FRONT_PORT:-5173}}

# Kill any existing processes on our ports
lsof -ti:$BACK_PORT | xargs kill 2>/dev/null
lsof -ti:$FRONT_PORT | xargs kill 2>/dev/null
fuser -k $BACK_PORT/tcp 2>/dev/null
fuser -k $FRONT_PORT/tcp 2>/dev/null

echo "Starting backend on :$BACK_PORT..."
cd backend
source venv/bin/activate
PORT=$BACK_PORT python3 run.py &
BACK_PID=$!
cd ..

echo "Starting frontend on :$FRONT_PORT..."
cd frontend
npx vite --port $FRONT_PORT &
FRONT_PID=$!
cd ..

echo ""
echo "CV Builder running:"
echo "  Frontend: http://localhost:$FRONT_PORT"
echo "  API:      http://localhost:$BACK_PORT/docs"
echo ""
echo "Press Ctrl+C to stop"

trap "kill $BACK_PID $FRONT_PID 2>/dev/null; exit" INT TERM
wait
