from fastapi import APIRouter, Depends
from pydantic import BaseModel
import aiosqlite
from database import get_db

router = APIRouter(prefix="/api/chat-logs", tags=["chat-logs"])


@router.get("/sessions")
async def list_sessions(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("""
        SELECT s.id, s.ip, s.user_agent, s.started_at, s.last_msg_at,
               COUNT(m.id) as message_count
        FROM chat_session s
        LEFT JOIN chat_message m ON m.session_id = s.id
        GROUP BY s.id
        ORDER BY s.last_msg_at DESC
        LIMIT 100
    """)
    return [dict(r) for r in rows]


@router.get("/sessions/{session_id}")
async def get_session(session_id: str, db: aiosqlite.Connection = Depends(get_db)):
    session = await db.execute_fetchall(
        "SELECT * FROM chat_session WHERE id = ?", (session_id,)
    )
    if not session:
        return {"error": "not found"}

    messages = await db.execute_fetchall(
        "SELECT id, role, content, intent, route, rating, note, response_time_ms, created_at "
        "FROM chat_message WHERE session_id = ? ORDER BY created_at",
        (session_id,)
    )
    return {
        "session": dict(session[0]),
        "messages": [dict(m) for m in messages],
    }


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM chat_session WHERE id = ?", (session_id,))
    await db.commit()


@router.get("/intents")
async def list_by_intent(
    intent: str | None = None,
    route: str | None = None,
    limit: int = 100,
    db: aiosqlite.Connection = Depends(get_db),
):
    """Review assistant answers grouped by intent / route for tuning.

    Query params:
    - intent: salary | audit | hors_cv_trivial | normal
    - route:  canned:salary | canned:audit | canned:hors_cv_trivial:<sub> | llm
    - limit:  max rows returned (default 100)
    """
    where = ["m.role = 'assistant'"]
    params: list = []
    if intent:
        where.append("m.intent = ?")
        params.append(intent)
    if route:
        where.append("m.route = ?")
        params.append(route)
    params.append(limit)
    sql = f"""
        SELECT m.id, m.session_id, m.intent, m.route, m.rating, m.note,
               m.response_time_ms, m.created_at,
               (SELECT content FROM chat_message u
                WHERE u.session_id = m.session_id AND u.role = 'user' AND u.id < m.id
                ORDER BY u.id DESC LIMIT 1) AS user_question,
               m.content AS answer
        FROM chat_message m
        WHERE {' AND '.join(where)}
        ORDER BY m.id DESC
        LIMIT ?
    """
    rows = await db.execute_fetchall(sql, params)
    return [dict(r) for r in rows]


@router.get("/intents/summary")
async def intent_summary(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("""
        SELECT intent,
               route,
               COUNT(*) AS n,
               AVG(response_time_ms) AS avg_ms,
               SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END) AS up,
               SUM(CASE WHEN rating = -1 THEN 1 ELSE 0 END) AS down
        FROM chat_message
        WHERE role = 'assistant'
        GROUP BY intent, route
        ORDER BY n DESC
    """)
    return [dict(r) for r in rows]


class FeedbackPayload(BaseModel):
    rating: int | None = None  # -1, 0, +1, or null to clear
    note: str | None = None


@router.post("/messages/{message_id}/feedback")
async def set_feedback(
    message_id: int,
    payload: FeedbackPayload,
    db: aiosqlite.Connection = Depends(get_db),
):
    """Annotate an assistant message with a rating (+1/-1) and a free-text note.

    Use this to mark answers as good/bad for later routing tuning.
    """
    await db.execute(
        "UPDATE chat_message SET rating = ?, note = ? WHERE id = ? AND role = 'assistant'",
        (payload.rating, payload.note, message_id),
    )
    await db.commit()
    row = await db.execute_fetchall(
        "SELECT id, intent, route, rating, note FROM chat_message WHERE id = ?",
        (message_id,),
    )
    return dict(row[0]) if row else {"error": "not found"}
