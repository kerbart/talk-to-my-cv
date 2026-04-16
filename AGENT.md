# AGENT.md — AI assistant bootstrap

This file helps Claude Code, Codex, Gemini, Cursor, or any AI coding assistant
get productive on this codebase immediately.

## What this project is

An interactive CV website with an LLM-powered chatbot. Visitors see a static CV
and can ask questions via a chat widget. The backend classifies user messages
by intent and either returns a deterministic canned response or streams from
Claude API.

## Stack

| Layer | Tech | Entry point |
|-------|------|-------------|
| Backend | Python 3.12, FastAPI, aiosqlite, anthropic SDK | `backend/main.py` |
| Frontend (admin) | Vue 3, Vite | `frontend/src/` |
| Frontend (visitor) | Vanilla JS, single HTML file | `nginx/public/index.html` |
| Reverse proxy | nginx | `nginx/nginx.conf` |
| Infra | Docker Compose | `docker-compose.yml` |
| DB | SQLite (WAL mode) | `backend/database.py` |

## Key files to know

```
backend/
  main.py                 App entrypoint, router registration, auth wiring
  routes_chat.py          Chat endpoint — intent classify → canned or LLM stream
  intent_router.py        Regex-based intent classifier (salary/audit/trivial/normal)
  intent_templates.yaml   Canned response templates (DATA — edit this, not code)
  prompts/system.md       System prompt template with {{placeholders}} from DB profile
  auth.py                 HTTP Basic Auth (admin:ADMIN_PASSWORD)
  database.py             Schema, migrations, connection pool
  routes_public.py        Read-only CV API (no auth)
  routes_chat_admin.py    Chat log review, feedback annotation (auth required)
  routes_*.py             CRUD for profile, skills, education, experience, projects

nginx/
  public/index.html       Visitor-facing CV + chat widget (self-contained, no build step)
  nginx.conf              Proxy rules: /api/public/* open, /api/* → backend

seed_*.py                 Demo data scripts (call the API with Basic Auth)
```

## How it runs

```bash
cp .env.example .env      # set ANTHROPIC_KEY
docker compose up -d       # builds backend + nginx (which builds Vue admin)
python3 seed_all.py        # seeds demo data via API (requires running containers)
# Visit http://localhost:4242
```

## Architecture decisions

### Intent router pattern
`intent_router.py` classifies every user message with regex before it reaches
the LLM. Three intents bypass Claude entirely with canned templates:
- **salary** — LLMs dodge salary figures (RLHF)
- **audit** — LLMs invent fake weaknesses to seem balanced
- **hors_cv_trivial** — LLMs dump contacts on off-topic questions

Regex patterns live in Python (logic). Templates live in `intent_templates.yaml` (data).

### System prompt templating
`prompts/system.md` uses `{{first_name}}`, `{{last_name}}`, `{{title}}` etc.
placeholders resolved from the DB `profile` table at runtime. This lets users
customize the prompt without touching Python.

### Auth model
- `/api/public/*` and `/api/public/chat` — open (visitor-facing)
- `/api/health` — open
- Everything else (`/api/profile`, `/api/skills`, `/api/chat-logs`, etc.) —
  HTTP Basic Auth, credentials: `admin` / `ADMIN_PASSWORD` env var (default `my/iacv`)

### Two frontends
- **Visitor CV** (`nginx/public/index.html`): vanilla JS, no framework, no build step.
  Fetches `/api/public/cv` and renders everything client-side.
- **Admin back-office** (`frontend/`): Vue 3 + Vite, built at Docker image build time,
  served under `/admin/`. CRUD for all CV data + chat log review.

## Personalizing with your own CV

The `cv-inputs/` directory is where the user drops their real CV files (PDF,
DOCX, TXT, Markdown, LinkedIn JSON export — any format). These files are
gitignored (they contain personal data).

**When the user asks you to populate the app with their CV data**, here is
what to do:

1. **Read** all files in `cv-inputs/` and extract: profile info, work
   experiences, education, skills, and side projects.
2. **Rewrite the seed scripts** with the extracted data:
   - `seed_profile_education.py` — profile fields + education entries
   - `seed_experiences.py` — work experiences with roles, missions, techs, successes
   - `seed_projects.py` — side projects with techs and features
   - `seed_skills.py` — skill categories and individual skills
3. **Update `backend/intent_templates.yaml`** — rewrite canned responses
   (salary range, audit/strengths, off-topic pivots) to match the user's
   actual profile, seniority, and contact details.
4. **Update `backend/prompts/system.md`** — adjust positioning, tone, and
   any domain-specific rules. The `{{placeholders}}` are resolved from the DB,
   but the surrounding text (tone, rules, guardrails) may need to reflect the
   user's actual role and industry.
5. **Run the seeds** to populate the database: `make clean && make up && make seed`

### Data model reference for seed scripts

**Profile fields**: `first_name`, `last_name`, `title`, `tagline`, `email`,
`phone`, `location`, `linkedin`, `github`, `website`, `photo_url`

**Experience fields**: `company`, `client`, `start_date` (YYYY-MM),
`end_date` (YYYY-MM or null), `is_current`, `title`, `contract_type`
(cdi/freelance/stage), `roles` (list of `{role_type, is_primary}`),
`context` (`{team_size, methodology, sector, description}`),
`missions` (list of `{description, sort_order}`),
`techs` (list of `{name}`),
`successes` (list of `{description, impact, sort_order}`)

**Education fields**: `institution`, `degree`, `field`, `start_year`,
`end_year`, `description`, `sort_order`

**Skill categories**: `name`, `sort_order`, each containing skills with
`name`, `level`, `sort_order`

**Project fields**: `name`, `tagline`, `description`, `url`, `github_url`,
`category` (side_project/open_source/infra), `status` (active/wip),
`techs` (list of `{name}`), `features` (list of `{description, sort_order}`)

## Common tasks

| Task | Command |
|------|---------|
| Start everything | `make up` |
| Seed demo data | `make seed` |
| View logs | `make logs` |
| Reset from scratch | `make clean && make up && make seed` |
| Edit canned responses | Edit `backend/intent_templates.yaml`, restart backend |
| Edit system prompt | Edit `backend/prompts/system.md`, restart backend |
| Edit CV data | Use admin UI at `/admin/` or re-run seed scripts |
| Run backend locally (no Docker) | `cd backend && pip install -r requirements.txt && python run.py` |

## Conventions

- Backend: Python, no type stubs, no docstrings unless logic is non-obvious
- Frontend admin: Vue 3 Composition API, no TypeScript
- Visitor frontend: vanilla JS only, no dependencies, no build step
- All API routes prefixed `/api/`
- Seeds call the HTTP API (not the DB directly) — they need running containers
- SQLite only, no ORM — raw SQL via aiosqlite
- No tests (yet)
