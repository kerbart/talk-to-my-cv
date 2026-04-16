#!/usr/bin/env python3
"""Seed demo experiences."""
import base64
import json
import os
import urllib.request

API = "http://localhost:4242/api/experiences"
_CREDS = base64.b64encode(f"admin:{os.environ.get('ADMIN_PASSWORD', 'my/iacv')}".encode()).decode()
AUTH_HEADER = f"Basic {_CREDS}"

EXPERIENCES = [
    {
        "company": "Acme Corp",
        "client": "",
        "start_date": "2022-03",
        "end_date": None,
        "is_current": True,
        "title": "Senior Software Engineer / Tech Lead",
        "contract_type": "cdi",
        "sort_order": 0,
        "roles": [
            {"role_type": "techlead", "is_primary": True},
            {"role_type": "architect", "is_primary": False},
        ],
        "context": {
            "team_size": "medium",
            "methodology": "scrum",
            "sector": "tech",
            "description": "Design and development of an AI-powered B2B platform with LLM agents for enterprise sales teams.",
        },
        "missions": [
            {"description": "Architecture and development of a RAG-based chatbot for internal knowledge base", "sort_order": 0},
            {"description": "Design of LLM agent orchestration pipeline (prompt routing, caching, streaming)", "sort_order": 1},
            {"description": "Migration from monolith to microservices (FastAPI + PostgreSQL + Redis)", "sort_order": 2},
            {"description": "Technical mentoring of 4 junior developers", "sort_order": 3},
        ],
        "techs": [{"name": t} for t in ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Redis", "Docker", "Azure"]],
        "successes": [
            {"description": "RAG chatbot deployed to production serving 500+ daily users", "impact": "30% reduction in support tickets", "sort_order": 0},
            {"description": "LLM response latency reduced from 8s to 2s via prompt caching", "impact": "Improved user engagement", "sort_order": 1},
        ],
    },
    {
        "company": "Globex Industries",
        "client": "",
        "start_date": "2019-09",
        "end_date": "2022-02",
        "is_current": False,
        "title": "Fullstack Developer",
        "contract_type": "cdi",
        "sort_order": 1,
        "roles": [
            {"role_type": "dev", "is_primary": True},
            {"role_type": "devops", "is_primary": False},
        ],
        "context": {
            "team_size": "medium",
            "methodology": "scrum",
            "sector": "retail",
            "description": "E-commerce platform redesign — React frontend + Node.js/Express backend, fully containerized.",
        },
        "missions": [
            {"description": "Frontend architecture (React / TypeScript / GraphQL)", "sort_order": 0},
            {"description": "Backend API development (Node.js / Express / PostgreSQL)", "sort_order": 1},
            {"description": "CI/CD pipeline setup (GitHub Actions / Docker / Kubernetes)", "sort_order": 2},
            {"description": "Performance optimization — Core Web Vitals improvement", "sort_order": 3},
        ],
        "techs": [{"name": t} for t in ["React", "TypeScript", "Node.js", "Express", "GraphQL", "PostgreSQL", "Docker", "Kubernetes"]],
        "successes": [
            {"description": "E-commerce platform launched in 8 months", "impact": "25% increase in conversion rate", "sort_order": 0},
            {"description": "Lighthouse score improved from 45 to 92", "impact": "Better SEO and user experience", "sort_order": 1},
        ],
    },
    {
        "company": "Initech",
        "client": "",
        "start_date": "2017-01",
        "end_date": "2019-08",
        "is_current": False,
        "title": "Backend Developer",
        "contract_type": "cdi",
        "sort_order": 2,
        "roles": [
            {"role_type": "dev", "is_primary": True},
        ],
        "context": {
            "team_size": "large",
            "methodology": "safe",
            "sector": "finance",
            "description": "Core banking API platform — Java/Spring Boot microservices handling payment processing.",
        },
        "missions": [
            {"description": "Development of payment processing microservices (Spring Boot / Kafka)", "sort_order": 0},
            {"description": "Database migration from Oracle to PostgreSQL", "sort_order": 1},
            {"description": "API gateway implementation with rate limiting and authentication", "sort_order": 2},
            {"description": "Load testing and performance tuning (Gatling)", "sort_order": 3},
        ],
        "techs": [{"name": t} for t in ["Java", "Spring Boot", "Kafka", "PostgreSQL", "Oracle", "Docker", "Gatling"]],
        "successes": [
            {"description": "Oracle to PostgreSQL migration completed with zero downtime", "impact": "40% reduction in infrastructure costs", "sort_order": 0},
        ],
    },
    {
        "company": "Umbrella Corp",
        "client": "",
        "start_date": "2014-09",
        "end_date": "2016-12",
        "is_current": False,
        "title": "Junior Developer",
        "contract_type": "cdi",
        "sort_order": 3,
        "roles": [
            {"role_type": "dev", "is_primary": True},
        ],
        "context": {
            "team_size": "small",
            "methodology": "scrum",
            "sector": "health",
            "description": "Internal tools development — CRM, reporting dashboards, data pipelines.",
        },
        "missions": [
            {"description": "Development of internal CRM (Django / PostgreSQL)", "sort_order": 0},
            {"description": "Reporting dashboards with data visualization (D3.js)", "sort_order": 1},
            {"description": "Automated data import pipelines from external partners", "sort_order": 2},
        ],
        "techs": [{"name": t} for t in ["Python", "Django", "PostgreSQL", "JavaScript", "D3.js", "Celery"]],
        "successes": [],
    },
]


def post(data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "Authorization": AUTH_HEADER}, method="POST")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
        return result["id"], result["company"], result.get("client", "")


for i, exp in enumerate(EXPERIENCES):
    eid, company, client = post(exp)
    label = f"{company}" + (f" / {client}" if client else "")
    print(f"  [{eid}] {label}")

print(f"\n--- {len(EXPERIENCES)} experiences created ---")
