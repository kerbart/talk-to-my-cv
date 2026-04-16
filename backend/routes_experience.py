from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from models import (
    ExperienceIn, ExperienceOut,
    ExperienceRoleIn, ExperienceRoleOut,
    ExperienceContextIn, ExperienceContextOut,
    ExperienceMissionIn, ExperienceMissionOut,
    ExperienceTechIn, ExperienceTechOut,
    ExperienceSuccessIn, ExperienceSuccessOut,
)

router = APIRouter(prefix="/api/experiences", tags=["experiences"])


async def _load_experience(db: aiosqlite.Connection, exp_id: int) -> ExperienceOut:
    rows = await db.execute_fetchall("SELECT * FROM experience WHERE id = ?", (exp_id,))
    if not rows:
        raise HTTPException(404, "Experience not found")
    e = rows[0]

    roles = await db.execute_fetchall(
        "SELECT * FROM experience_role WHERE experience_id = ?", (exp_id,)
    )
    ctx_rows = await db.execute_fetchall(
        "SELECT * FROM experience_context WHERE experience_id = ?", (exp_id,)
    )
    missions = await db.execute_fetchall(
        "SELECT * FROM experience_mission WHERE experience_id = ? ORDER BY sort_order", (exp_id,)
    )
    techs = await db.execute_fetchall(
        "SELECT * FROM experience_tech WHERE experience_id = ?", (exp_id,)
    )
    successes = await db.execute_fetchall(
        "SELECT * FROM experience_success WHERE experience_id = ? ORDER BY sort_order", (exp_id,)
    )

    ctx = None
    if ctx_rows:
        c = ctx_rows[0]
        ctx = ExperienceContextOut(
            id=c["id"], team_size=c["team_size"], methodology=c["methodology"],
            sector=c["sector"], description=c["description"],
        )

    return ExperienceOut(
        id=e["id"], company=e["company"], client=e["client"],
        start_date=e["start_date"], end_date=e["end_date"],
        is_current=bool(e["is_current"]), title=e["title"],
        contract_type=e["contract_type"], sort_order=e["sort_order"],
        notes=e["notes"] or "",
        roles=[ExperienceRoleOut(id=r["id"], role_type=r["role_type"],
               is_primary=bool(r["is_primary"])) for r in roles],
        context=ctx,
        missions=[ExperienceMissionOut(id=m["id"], description=m["description"],
                  sort_order=m["sort_order"]) for m in missions],
        techs=[ExperienceTechOut(id=t["id"], name=t["name"]) for t in techs],
        successes=[ExperienceSuccessOut(id=s["id"], description=s["description"],
                   impact=s["impact"], sort_order=s["sort_order"]) for s in successes],
    )


async def _save_sub_entities(db: aiosqlite.Connection, exp_id: int, data: ExperienceIn):
    # Roles
    await db.execute("DELETE FROM experience_role WHERE experience_id = ?", (exp_id,))
    for r in data.roles:
        await db.execute(
            "INSERT INTO experience_role (experience_id, role_type, is_primary) VALUES (?, ?, ?)",
            (exp_id, r.role_type, int(r.is_primary)),
        )

    # Context
    await db.execute("DELETE FROM experience_context WHERE experience_id = ?", (exp_id,))
    if data.context:
        c = data.context
        await db.execute(
            "INSERT INTO experience_context (experience_id, team_size, methodology, sector, description) VALUES (?, ?, ?, ?, ?)",
            (exp_id, c.team_size, c.methodology, c.sector, c.description),
        )

    # Missions
    await db.execute("DELETE FROM experience_mission WHERE experience_id = ?", (exp_id,))
    for m in data.missions:
        await db.execute(
            "INSERT INTO experience_mission (experience_id, description, sort_order) VALUES (?, ?, ?)",
            (exp_id, m.description, m.sort_order),
        )

    # Techs
    await db.execute("DELETE FROM experience_tech WHERE experience_id = ?", (exp_id,))
    for t in data.techs:
        await db.execute(
            "INSERT INTO experience_tech (experience_id, name) VALUES (?, ?)",
            (exp_id, t.name),
        )

    # Successes
    await db.execute("DELETE FROM experience_success WHERE experience_id = ?", (exp_id,))
    for s in data.successes:
        await db.execute(
            "INSERT INTO experience_success (experience_id, description, impact, sort_order) VALUES (?, ?, ?, ?)",
            (exp_id, s.description, s.impact, s.sort_order),
        )


@router.get("", response_model=list[ExperienceOut])
async def list_experiences(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("SELECT id FROM experience ORDER BY sort_order, start_date DESC")
    return [await _load_experience(db, r["id"]) for r in rows]


@router.get("/{exp_id}", response_model=ExperienceOut)
async def get_experience(exp_id: int, db: aiosqlite.Connection = Depends(get_db)):
    return await _load_experience(db, exp_id)


@router.post("", response_model=ExperienceOut, status_code=201)
async def create_experience(data: ExperienceIn, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute(
        """INSERT INTO experience (company, client, start_date, end_date, is_current, title, contract_type, sort_order, notes)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (data.company, data.client, data.start_date, data.end_date,
         int(data.is_current), data.title, data.contract_type, data.sort_order, data.notes),
    )
    exp_id = cur.lastrowid
    await _save_sub_entities(db, exp_id, data)
    await db.commit()
    return await _load_experience(db, exp_id)


@router.put("/{exp_id}", response_model=ExperienceOut)
async def update_experience(exp_id: int, data: ExperienceIn, db: aiosqlite.Connection = Depends(get_db)):
    existing = await db.execute_fetchall("SELECT id FROM experience WHERE id = ?", (exp_id,))
    if not existing:
        raise HTTPException(404)
    await db.execute(
        """UPDATE experience SET company=?, client=?, start_date=?, end_date=?, is_current=?,
           title=?, contract_type=?, sort_order=?, notes=?, updated_at=CURRENT_TIMESTAMP WHERE id=?""",
        (data.company, data.client, data.start_date, data.end_date,
         int(data.is_current), data.title, data.contract_type, data.sort_order, data.notes, exp_id),
    )
    await _save_sub_entities(db, exp_id, data)
    await db.commit()
    return await _load_experience(db, exp_id)


@router.delete("/{exp_id}", status_code=204)
async def delete_experience(exp_id: int, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM experience WHERE id = ?", (exp_id,))
    await db.commit()


# --- Export JSON complet ---

@router.get("/export/full")
async def export_cv(db: aiosqlite.Connection = Depends(get_db)):
    from routes_profile import get_profile
    from routes_skills import list_categories
    from routes_education import list_education

    profile = await get_profile(db)
    skills = await list_categories(db)
    education = await list_education(db)
    experiences = await list_experiences(db)

    return {
        "profile": profile,
        "skill_categories": skills,
        "education": education,
        "experiences": experiences,
    }
