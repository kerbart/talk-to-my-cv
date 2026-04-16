#!/usr/bin/env python3
"""Seed demo skills."""
import base64
import json
import os
import urllib.request

_CREDS = base64.b64encode(f"admin:{os.environ.get('ADMIN_PASSWORD', 'my/iacv')}".encode()).decode()
AUTH_HEADER = f"Basic {_CREDS}"


def req(path, method="GET", data=None):
    url = f"http://localhost:4242/api/skills{path}"
    body = json.dumps(data).encode() if data else None
    r = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "Authorization": AUTH_HEADER}, method=method)
    with urllib.request.urlopen(r) as resp:
        if resp.status == 204:
            return None
        return json.loads(resp.read())


# Delete all existing categories
cats = req("/categories")
for c in cats:
    req(f"/categories/{c['id']}", method="DELETE")
print("Cleared existing skills.")

SKILLS = {
    "Backend": [
        "Python", "FastAPI", "Django", "Java", "Spring Boot",
        "Node.js", "Express", "REST API", "GraphQL",
    ],
    "Frontend": [
        "React", "TypeScript", "Vue.js", "HTML/CSS",
        "Tailwind CSS", "Vite", "Webpack",
    ],
    "AI / LLM": [
        "Claude API", "OpenAI API", "LangChain", "RAG pipelines",
        "Prompt engineering", "ChromaDB", "Ollama",
    ],
    "Data": [
        "PostgreSQL", "Redis", "MongoDB", "Elasticsearch",
        "Kafka", "SQLite",
    ],
    "DevOps / Cloud": [
        "Docker", "Kubernetes", "GitHub Actions",
        "Azure", "GCP", "Terraform", "Nginx",
    ],
    "Practices": [
        "Microservices", "TDD", "CI/CD", "Agile / Scrum",
        "Code review", "Technical mentoring",
    ],
}

for order, (cat_name, skills) in enumerate(SKILLS.items()):
    cat = req("/categories", method="POST", data={"name": cat_name, "sort_order": order})
    cat_id = cat["id"]
    for s_order, skill_name in enumerate(skills):
        req(f"/categories/{cat_id}/skills", method="POST", data={
            "name": skill_name, "level": "confirmed", "sort_order": s_order,
        })
    print(f"  [{cat_id}] {cat_name}: {len(skills)} skills")

print(f"\n--- {len(SKILLS)} categories, {sum(len(v) for v in SKILLS.values())} skills ---")
