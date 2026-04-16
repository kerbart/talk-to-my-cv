# CV Chat — Interactive CV with LLM-powered chatbot

A self-hosted interactive CV website with a chat endpoint powered by
Anthropic Claude. A regex-based intent router intercepts sensitive topics
(salary, self-criticism, off-topic trivia) and returns deterministic canned
responses instead of relying on LLM RLHF behavior.

## Tech stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.12, FastAPI, aiosqlite |
| LLM | Anthropic Claude (streaming, prompt caching) |
| Frontend (visitor) | Vanilla JS — single HTML file, no build step |
| Frontend (admin) | Vue 3, Vite |
| Reverse proxy | nginx |
| Database | SQLite (WAL mode) |
| Infra | Docker Compose |

The LLM integration currently uses the Anthropic SDK. The architecture
(intent router + prompt template + SSE streaming) is provider-agnostic
and can be adapted to OpenAI, Mistral, or any streaming-capable API.

## Quick start

```bash
git clone https://github.com/kerbart/talk-to-my-cv.git
cd talk-to-my-cv
cp .env.example .env          # set your ANTHROPIC_KEY
docker compose up -d           # build + start
python3 seed_all.py            # seed the demo profile (Alex Martin)
open http://localhost:4242     # visitor chat
open http://localhost:4242/admin  # back-office (admin / my/iacv)
```

Makefile shortcuts: `make up`, `make seed`, `make logs`, `make clean`.

## Intent router — guardrails without fine-tuning

The core original feature. `intent_router.py` classifies every user message
with regex **before** it reaches the LLM. Three categories are intercepted
with deterministic canned responses:

| Intent | Problem with LLMs | Solution |
|--------|-------------------|----------|
| **salary** | RLHF makes models dodge salary figures | Canned market-rate range |
| **audit** ("be honest about weaknesses") | Models invent fake weaknesses to seem balanced | Curated factual answer |
| **hors_cv_trivial** (age, family, appearance...) | Models dump contacts and end with questions | Light pivot back to CV |

Everything else goes to Claude with the full CV data as context.

Regex patterns live in Python (`intent_router.py`). Response templates live in
YAML (`intent_templates.yaml`) — edit the data, not the code.

## Customizing

### With an AI assistant (recommended)

1. Drop your CV files (PDF, DOCX, TXT, Markdown...) into `cv-inputs/`
2. Ask your AI coding assistant:
   > Read the files in cv-inputs/ and rewrite the seed scripts with my data.
   > Also update intent_templates.yaml and prompts/system.md to match my profile.
3. Run `make clean && make up && make seed`

See `AGENT.md` for the full data model reference.

### Manually

| What | Where |
|------|-------|
| Assistant tone & rules | `backend/prompts/system.md` — template with `{{placeholders}}` |
| Canned responses | `backend/intent_templates.yaml` |
| CV data | Admin UI at `/admin/`, or edit `seed_*.py` |
| Intent classification rules | `backend/intent_router.py` (regex patterns) |

## Security

- Admin routes protected by HTTP Basic Auth (`admin` / `ADMIN_PASSWORD` env var)
- Default password is `my/iacv` — **change it in `.env` before exposing**
- `ANTHROPIC_KEY` read from `.env` — never committed
- No rate limiting by default — add one if you go public
- Warning printed at startup if admin password is still the default

## Project structure

```
backend/
  main.py                 FastAPI app, router registration, auth wiring
  routes_chat.py          Chat: intent classify -> canned or LLM stream
  intent_router.py        Regex classifier (logic)
  intent_templates.yaml   Canned templates (data)
  prompts/system.md       System prompt template
  auth.py                 HTTP Basic Auth
  database.py             SQLite schema + migrations
  routes_public.py        Read-only CV API (no auth)
  routes_chat_admin.py    Chat log review + feedback (auth)
  routes_*.py             CRUD for CV data (auth)
frontend/                 Vue 3 admin back-office
nginx/
  public/index.html       Visitor CV + chat (vanilla JS)
  nginx.conf              Reverse proxy
seed_*.py                 Demo data scripts
```

## License

MIT
