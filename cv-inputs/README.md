# cv-inputs/

Drop your CV files here. Any format works:

- PDF (`.pdf`)
- Word (`.docx`)
- Plain text (`.txt`)
- Markdown (`.md`)
- JSON export from LinkedIn, etc.

Then ask your AI coding assistant (Claude Code, Codex, Gemini, Cursor...):

> Read the files in `cv-inputs/` and rewrite the seed scripts
> (`seed_profile_education.py`, `seed_experiences.py`, `seed_projects.py`,
> `seed_skills.py`) with my real data. Also update
> `backend/intent_templates.yaml` and `backend/prompts/system.md` to match
> my profile.

The assistant will parse your CV, extract profile, experiences, skills,
education, and projects, and generate the seed data automatically.
