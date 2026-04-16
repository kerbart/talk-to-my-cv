#!/usr/bin/env python3
"""Seed demo profile and education."""
import base64
import json
import os
import urllib.request

BASE = "http://localhost:4242/api"
_CREDS = base64.b64encode(f"admin:{os.environ.get('ADMIN_PASSWORD', 'my/iacv')}".encode()).decode()
AUTH_HEADER = f"Basic {_CREDS}"


def put(path, data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(
        f"{BASE}{path}", data=body,
        headers={"Content-Type": "application/json", "Authorization": AUTH_HEADER},
        method="PUT",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def post(path, data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(
        f"{BASE}{path}", data=body,
        headers={"Content-Type": "application/json", "Authorization": AUTH_HEADER},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


# --- Profile ---
PROFILE = {
    "first_name": "Alex",
    "last_name": "Martin",
    "title": "Senior Software Engineer",
    "tagline": (
        "Fullstack engineer building with LLMs. Pragmatic craftsman who ships "
        "software that reaches production, handles load, and solves the actual "
        "problem. Comfortable across the stack — Python and TypeScript by choice, "
        "Java by training. Chronically curious: when a new tech surfaces, I dive in. "
        "Discovery is the best part of the job.\n\n"
        "AI shifted my trajectory. Not the hype — the practitioner's path: I understand "
        "the trade-offs, I know where the leverage is, whether it's accelerating delivery "
        "or generating measurable ROI. I use it, I ship it, I architect it."
    ),
    "email": "alex@example.com",
    "phone": "",
    "location": "Paris, France",
    "linkedin": "linkedin.com/in/alex-martin-demo",
    "github": "github.com/alex-demo",
    "website": "",
    "photo_url": "",
}

result = put("/profile", PROFILE)
print(f"Profile updated: {result['first_name']} {result['last_name']}")

# --- Education ---
EDUCATION = [
    {
        "institution": "Universite Paris-Saclay",
        "degree": "Master of Science",
        "field": "Computer Science",
        "start_year": 2012,
        "end_year": 2014,
        "description": "Paris",
        "sort_order": 0,
    },
    {
        "institution": "Universite Paris-Saclay",
        "degree": "Licence",
        "field": "Computer Science",
        "start_year": 2009,
        "end_year": 2012,
        "description": "Paris",
        "sort_order": 1,
    },
]

for edu in EDUCATION:
    result = post("/education", edu)
    print(f"  [{result['id']}] {result['institution']} — {result['degree']}")

print(f"\n--- Profile + {len(EDUCATION)} educations seeded ---")
