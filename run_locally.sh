#!/bin/bash

# Kill any existing processes on these ports
echo "Stopping any existing processes on ports 3000, 8000-8005..."
lsof -ti:3000,8000,8001,8002,8003,8004,8005 | xargs kill -9 2>/dev/null

# Set common environment variables for local development
export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
export GOOGLE_CLOUD_LOCATION="us-central1"
export GOOGLE_GENAI_USE_VERTEXAI="False" # Use Gemini API locally
export GOOGLE_API_KEY="YOUR_API_KEY_HERE"

echo "Starting Researcher Agent on port 8001..."
cd researcher
APP_URL=http://localhost:8001 uv run uvicorn app.server:app --host 0.0.0.0 --port 8001 &
RESEARCHER_PID=$!
cd ..

echo "Starting Judge Agent on port 8002..."
cd judge
APP_URL=http://localhost:8002 uv run uvicorn app.server:app --host 0.0.0.0 --port 8002 &
JUDGE_PID=$!
cd ..

echo "Starting Content Builder Agent on port 8003..."
cd content_builder
APP_URL=http://localhost:8003 uv run uvicorn app.server:app --host 0.0.0.0 --port 8003 &
CONTENT_BUILDER_PID=$!
cd ..

echo "Starting Academic Scholar Agent on port 8004..."
cd academic_scholar
APP_URL=http://localhost:8004 uv run uvicorn app.server:app --host 0.0.0.0 --port 8004 &
ACADEMIC_SCHOLAR_PID=$!
cd ..

echo "Starting Asset Gatherer Agent on port 8005..."
cd asset_gatherer
APP_URL=http://localhost:8005 uv run uvicorn app.server:app --host 0.0.0.0 --port 8005 &
ASSET_GATHERER_PID=$!
cd ..

# Wait a bit for them to start up
sleep 10

echo "Starting Orchestrator Agent on port 8000..."
cd orchestrator
export APP_URL=http://localhost:8000
export RESEARCHER_AGENT_CARD_URL=http://localhost:8001/.well-known/agent.json
export JUDGE_AGENT_CARD_URL=http://localhost:8002/.well-known/agent.json
export CONTENT_BUILDER_AGENT_CARD_URL=http://localhost:8003/.well-known/agent.json
export ACADEMIC_SCHOLAR_AGENT_CARD_URL=http://localhost:8004/.well-known/agent.json
export ASSET_GATHERER_AGENT_CARD_URL=http://localhost:8005/.well-known/agent.json

uv run uvicorn app.server:app --host 0.0.0.0 --port 8000 &
ORCHESTRATOR_PID=$!
cd ..

echo "Starting Next.js Frontend on port 3000..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo "All agents started!"
echo "Frontend: http://localhost:3000"
echo "Orchestrator (API): http://localhost:8000"
echo "Researcher: http://localhost:8001"
echo "Judge: http://localhost:8002"
echo "Content Builder: http://localhost:8003"
echo ""
echo "Press Ctrl+C to stop all agents."

# Wait for all processes
trap "kill $RESEARCHER_PID $JUDGE_PID $CONTENT_BUILDER_PID $ACADEMIC_SCHOLAR_PID $ASSET_GATHERER_PID $ORCHESTRATOR_PID $FRONTEND_PID; exit" INT
wait
