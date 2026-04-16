from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from models import SkillCategoryIn, SkillCategoryOut, SkillIn, SkillOut

router = APIRouter(prefix="/api/skills", tags=["skills"])


async def _build_category(db, row) -> SkillCategoryOut:
    skills = await db.execute_fetchall(
        "SELECT * FROM skill WHERE category_id = ? ORDER BY sort_order", (row["id"],)
    )
    return SkillCategoryOut(
        id=row["id"],
        name=row["name"],
        sort_order=row["sort_order"],
        skills=[SkillOut(id=s["id"], category_id=s["category_id"], name=s["name"],
                         level=s["level"], is_highlight=bool(s["is_highlight"]),
                         sort_order=s["sort_order"]) for s in skills],
    )


@router.get("/categories", response_model=list[SkillCategoryOut])
async def list_categories(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("SELECT * FROM skill_category ORDER BY sort_order")
    return [await _build_category(db, r) for r in rows]


@router.post("/categories", response_model=SkillCategoryOut, status_code=201)
async def create_category(data: SkillCategoryIn, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute(
        "INSERT INTO skill_category (name, sort_order) VALUES (?, ?)",
        (data.name, data.sort_order),
    )
    await db.commit()
    row = (await db.execute_fetchall("SELECT * FROM skill_category WHERE id = ?", (cur.lastrowid,)))[0]
    return await _build_category(db, row)


@router.put("/categories/{cat_id}", response_model=SkillCategoryOut)
async def update_category(cat_id: int, data: SkillCategoryIn, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute(
        "UPDATE skill_category SET name = ?, sort_order = ? WHERE id = ?",
        (data.name, data.sort_order, cat_id),
    )
    await db.commit()
    row = await db.execute_fetchall("SELECT * FROM skill_category WHERE id = ?", (cat_id,))
    if not row:
        raise HTTPException(404)
    return await _build_category(db, row[0])


@router.delete("/categories/{cat_id}", status_code=204)
async def delete_category(cat_id: int, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM skill_category WHERE id = ?", (cat_id,))
    await db.commit()


@router.post("/categories/{cat_id}/skills", response_model=SkillOut, status_code=201)
async def create_skill(cat_id: int, data: SkillIn, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute(
        "INSERT INTO skill (category_id, name, level, is_highlight, sort_order) VALUES (?, ?, ?, ?, ?)",
        (cat_id, data.name, data.level, int(data.is_highlight), data.sort_order),
    )
    await db.commit()
    row = (await db.execute_fetchall("SELECT * FROM skill WHERE id = ?", (cur.lastrowid,)))[0]
    return SkillOut(id=row["id"], category_id=row["category_id"], name=row["name"],
                    level=row["level"], is_highlight=bool(row["is_highlight"]),
                    sort_order=row["sort_order"])


@router.put("/skills/{skill_id}", response_model=SkillOut)
async def update_skill(skill_id: int, data: SkillIn, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute(
        "UPDATE skill SET name = ?, level = ?, is_highlight = ?, sort_order = ? WHERE id = ?",
        (data.name, data.level, int(data.is_highlight), data.sort_order, skill_id),
    )
    await db.commit()
    row = await db.execute_fetchall("SELECT * FROM skill WHERE id = ?", (skill_id,))
    if not row:
        raise HTTPException(404)
    r = row[0]
    return SkillOut(id=r["id"], category_id=r["category_id"], name=r["name"],
                    level=r["level"], is_highlight=bool(r["is_highlight"]),
                    sort_order=r["sort_order"])


@router.delete("/skills/{skill_id}", status_code=204)
async def delete_skill(skill_id: int, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM skill WHERE id = ?", (skill_id,))
    await db.commit()
