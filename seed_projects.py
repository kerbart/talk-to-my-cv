#!/usr/bin/env python3
"""Seed demo side projects."""
import base64
import json
import os
import urllib.request

API = "http://localhost:4242/api/projects"
_CREDS = base64.b64encode(f"admin:{os.environ.get('ADMIN_PASSWORD', 'my/iacv')}".encode()).decode()
AUTH_HEADER = f"Basic {_CREDS}"

PROJECTS = [
    {
        "name": "SlackBot AI",
        "tagline": "AI-powered Slack bot for team Q&A over internal docs",
        "description": "A Slack bot that uses RAG (Retrieval-Augmented Generation) to answer team questions based on internal documentation. Indexes Confluence/Notion pages into a vector store, retrieves relevant context, and generates answers via Claude API. Supports threaded conversations with memory.",
        "url": "",
        "github_url": "https://github.com/alex-demo/slackbot-ai",
        "category": "side_project",
        "status": "active",
        "sort_order": 0,
        "techs": [
            {"name": "Python"}, {"name": "FastAPI"}, {"name": "LangChain"},
            {"name": "ChromaDB"}, {"name": "Claude API"}, {"name": "Slack SDK"},
            {"name": "Docker"},
        ],
        "features": [
            {"description": "RAG pipeline with ChromaDB vector indexing over internal docs", "sort_order": 0},
            {"description": "Slack threaded conversations with session memory", "sort_order": 1},
            {"description": "Multi-source ingestion: Confluence, Notion, Markdown files", "sort_order": 2},
            {"description": "Admin commands for re-indexing and monitoring usage stats", "sort_order": 3},
        ],
    },
    {
        "name": "WeatherAPI Dashboard",
        "tagline": "Real-time weather dashboard with historical data analysis",
        "description": "Full-stack weather monitoring application. Backend collects data from OpenWeatherMap API and stores it in PostgreSQL. Frontend displays real-time conditions, 7-day forecasts, and historical trends with interactive charts. Deployed with Docker Compose.",
        "url": "",
        "github_url": "https://github.com/alex-demo/weather-dashboard",
        "category": "side_project",
        "status": "active",
        "sort_order": 1,
        "techs": [
            {"name": "React"}, {"name": "TypeScript"}, {"name": "Vite"},
            {"name": "Node.js"}, {"name": "Express"}, {"name": "PostgreSQL"},
            {"name": "Docker Compose"}, {"name": "Chart.js"},
        ],
        "features": [
            {"description": "Real-time weather data collection and storage (cron-based polling)", "sort_order": 0},
            {"description": "Interactive charts for temperature, humidity, pressure trends", "sort_order": 1},
            {"description": "7-day forecast with hourly breakdown", "sort_order": 2},
            {"description": "Multi-city comparison view", "sort_order": 3},
        ],
    },
    {
        "name": "Homelab",
        "tagline": "Self-hosted infrastructure with 20+ services via Docker Compose",
        "description": "Personal server infrastructure running 20+ self-hosted services via Docker Compose and Cloudflare Tunnel. Includes Home Assistant for home automation, Jellyfin for media, Ollama for local LLM experiments, n8n for workflow automation, and AdGuard for DNS filtering.",
        "url": "",
        "github_url": "",
        "category": "infra",
        "status": "active",
        "sort_order": 2,
        "techs": [
            {"name": "Ubuntu Server"}, {"name": "Docker Compose"},
            {"name": "Cloudflare Tunnel"}, {"name": "Nginx"},
            {"name": "Home Assistant"}, {"name": "Ollama"},
            {"name": "n8n"}, {"name": "Jellyfin"},
        ],
        "features": [
            {"description": "20+ services exposed via Cloudflare Tunnel (zero open ports)", "sort_order": 0},
            {"description": "Home automation with Home Assistant + voice assistant (Piper/Whisper)", "sort_order": 1},
            {"description": "Local LLM experiments via Ollama", "sort_order": 2},
            {"description": "Automated monitoring and alerting with custom dashboard", "sort_order": 3},
        ],
    },
]


def post(data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "Authorization": AUTH_HEADER}, method="POST")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
        return result["id"], result["name"]


for p in PROJECTS:
    pid, name = post(p)
    print(f"  [{pid}] {name}")

print(f"\n--- {len(PROJECTS)} projects created ---")
