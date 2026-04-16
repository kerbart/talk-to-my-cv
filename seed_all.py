#!/usr/bin/env python3
"""
Seed the demo CV data (Alex Martin) via the API.

Usage:
    docker compose exec backend python seed_all.py
    # or, if the API is running locally:
    python seed_all.py
"""
import subprocess
import sys
import os

SCRIPTS = [
    "seed_profile_education.py",
    "seed_skills.py",
    "seed_experiences.py",
    "seed_projects.py",
]

root = os.path.dirname(os.path.abspath(__file__))

for script in SCRIPTS:
    path = os.path.join(root, script)
    print(f"\n{'='*60}")
    print(f"Running {script}...")
    print(f"{'='*60}")
    result = subprocess.run([sys.executable, path], cwd=root)
    if result.returncode != 0:
        print(f"\nERROR: {script} failed with exit code {result.returncode}")
        sys.exit(1)

print("\n" + "=" * 60)
print("All demo data seeded successfully!")
print("=" * 60)
