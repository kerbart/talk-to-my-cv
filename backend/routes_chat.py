"""CV chatbot endpoint.

Pipeline per user message:
1. Classify intent (intent_router.classify) from the latest user turn.
2. If intent is salary / audit / known hors_cv_trivial → stream a canned
   template and skip the LLM entirely. This is deterministic and avoids
   three RLHF failure modes where Claude refuses to give a salary range,
   invents fake weaknesses on "dur et honnête" audits, or dumps a contact
   list on trivial hors-CV questions.
3. Otherwise → stream from Claude with cached system prompt + CV JSON.

Every message pair is logged with its intent and route so we can review
and iterate on the routing rules over time (see /api/public/chat/admin/intents).
"""

import asyncio
import json
import os
import pathlib
import time

import aiosqlite
import anthropic
from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from database import get_db
from intent_router import canned_response, classify

router = APIRouter(prefix="/api/public/chat", tags=["chat"])

client = anthropic.AsyncAnthropic(api_key=os.environ.get("ANTHROPIC_KEY", ""))

MODEL = "claude-opus-4-7"

_PROMPT_TEMPLATE = (
    pathlib.Path(__file__).resolve().parent / "prompts" / "system.md"
).read_text(encoding="utf-8")

_PROFILE_PLACEHOLDERS = (
    "first_name", "last_name", "title", "tagline", "email", "linkedin",
)


def _build_system_prompt(profile_dict: dict) -> str:
    """Resolve {{placeholders}} in the prompt template from profile data."""
    prompt = _PROMPT_TEMPLATE
    for key in _PROFILE_PLACEHOLDERS:
        prompt = prompt.replace("{{" + key + "}}", str(profile_dict.get(key, "")))
    return prompt


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    session_id: str = ""


async def _get_cv_json(db: aiosqlite.Connection) -> tuple[str, dict]:
    """Return (cv_json_string, profile_dict)."""
    from routes_education import list_education
    from routes_experience import list_experiences
    from routes_profile import get_profile
    from routes_projects import list_projects
    from routes_skills import list_categories

    profile = await get_profile(db)
    skills = await list_categories(db)
    education = await list_education(db)
    experiences = await list_experiences(db)
    projects = await list_projects(db)

    profile_dict = profile.model_dump() if hasattr(profile, "model_dump") else dict(profile)
    data = {
        "profile": profile_dict,
        "skill_categories": [s.model_dump() if hasattr(s, "model_dump") else dict(s) for s in skills],
        "education": [e.model_dump() if hasattr(e, "model_dump") else dict(e) for e in education],
        "experiences": [e.model_dump() if hasattr(e, "model_dump") else dict(e) for e in experiences],
        "projects": [p.model_dump() if hasattr(p, "model_dump") else dict(p) for p in projects],
    }
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")), profile_dict


async def _track(
    db: aiosqlite.Connection,
    session_id: str,
    ip: str,
    ua: str,
    referer: str,
    country: str,
    user_msg: str,
    ai_msg: str,
    response_time_ms: int,
    intent: str,
    route: str,
) -> None:
    await db.execute(
        """INSERT INTO chat_session (id, ip, user_agent, referer, country, started_at, last_msg_at)
           VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
           ON CONFLICT(id) DO UPDATE SET last_msg_at = CURRENT_TIMESTAMP""",
        (session_id, ip, ua, referer, country),
    )
    await db.execute(
        "INSERT INTO chat_message (session_id, role, content, content_length, intent, route) "
        "VALUES (?, 'user', ?, ?, ?, ?)",
        (session_id, user_msg, len(user_msg), intent, route),
    )
    await db.execute(
        "INSERT INTO chat_message (session_id, role, content, content_length, response_time_ms, intent, route) "
        "VALUES (?, 'assistant', ?, ?, ?, ?, ?)",
        (session_id, ai_msg, len(ai_msg), response_time_ms, intent, route),
    )
    await db.commit()


async def _stream_canned(text: str, chunk: int = 18, delay: float = 0.025):
    """Yield canned text in small chunks to match LLM streaming UX."""
    for i in range(0, len(text), chunk):
        yield text[i : i + chunk]
        await asyncio.sleep(delay)


@router.post("")
async def chat(req: ChatRequest, request: Request, db: aiosqlite.Connection = Depends(get_db)):
    user_msg = req.messages[-1].content if req.messages else ""
    session_id = req.session_id or "unknown"
    ip = (
        request.headers.get("cf-connecting-ip")
        or request.headers.get("x-real-ip")
        or (request.client.host if request.client else "")
    )
    ua = request.headers.get("user-agent", "")
    referer = request.headers.get("referer", "")
    country = request.headers.get("cf-ipcountry", "")

    intent, sub_intent = classify(user_msg)
    canned = canned_response(intent, sub_intent)

    if canned:
        route = f"canned:{intent}" + (f":{sub_intent}" if sub_intent else "")

        async def generate_canned():
            t0 = time.monotonic()
            async for chunk in _stream_canned(canned):
                yield f"data: {json.dumps({'text': chunk})}\n\n"
            response_time_ms = int((time.monotonic() - t0) * 1000)
            await _track(
                db, session_id, ip, ua, referer, country,
                user_msg, canned, response_time_ms, intent, route,
            )
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate_canned(), media_type="text/event-stream")

    if not os.environ.get("ANTHROPIC_KEY"):
        no_key_msg = (
            "**ANTHROPIC_KEY is not set.** "
            "Add your API key to `.env` and restart:\n\n"
            "```\nANTHROPIC_KEY=sk-ant-your-key-here\n```\n\n"
            "Canned responses (salary, audit, off-topic) work without a key — "
            "try asking about salary to see the intent router in action."
        )

        async def generate_no_key():
            yield f"data: {json.dumps({'text': no_key_msg})}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate_no_key(), media_type="text/event-stream")

    cv_json, profile_dict = await _get_cv_json(db)
    system_prompt = _build_system_prompt(profile_dict)
    messages = [{"role": m.role, "content": m.content} for m in req.messages[-20:]]
    collected: list[str] = []

    async def generate_llm():
        t0 = time.monotonic()
        async with client.messages.stream(
            model=MODEL,
            max_tokens=1024,
            system=[
                {
                    "type": "text",
                    "text": system_prompt + cv_json,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=messages,
        ) as stream:
            async for text in stream.text_stream:
                collected.append(text)
                yield f"data: {json.dumps({'text': text})}\n\n"

        response_time_ms = int((time.monotonic() - t0) * 1000)
        ai_msg = "".join(collected)
        await _track(
            db, session_id, ip, ua, referer, country,
            user_msg, ai_msg, response_time_ms, intent, "llm",
        )
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate_llm(), media_type="text/event-stream")
