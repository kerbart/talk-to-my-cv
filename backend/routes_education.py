from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from models import EducationIn, EducationOut

router = APIRouter(prefix="/api/education", tags=["education"])


def _row_to_edu(r) -> EducationOut:
    return EducationOut(
        id=r["id"], institution=r["institution"], degree=r["degree"],
        field=r["field"], start_year=r["start_year"], end_year=r["end_year"],
        description=r["description"], sort_order=r["sort_order"],
    )


@router.get("", response_model=list[EducationOut])
async def list_education(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("SELECT * FROM education ORDER BY sort_order, start_year DESC")
    return [_row_to_edu(r) for r in rows]


@router.post("", response_model=EducationOut, status_code=201)
async def create_education(data: EducationIn, db: aiosqlite.Connection = Depends(get_db)):
    d = data.model_dump()
    cols = ", ".join(d.keys())
    placeholders = ", ".join("?" for _ in d)
    cur = await db.execute(f"INSERT INTO education ({cols}) VALUES ({placeholders})", list(d.values()))
    await db.commit()
    row = (await db.execute_fetchall("SELECT * FROM education WHERE id = ?", (cur.lastrowid,)))[0]
    return _row_to_edu(row)


@router.put("/{edu_id}", response_model=EducationOut)
async def update_education(edu_id: int, data: EducationIn, db: aiosqlite.Connection = Depends(get_db)):
    d = data.model_dump()
    sets = ", ".join(f"{k} = ?" for k in d)
    await db.execute(f"UPDATE education SET {sets} WHERE id = ?", list(d.values()) + [edu_id])
    await db.commit()
    row = await db.execute_fetchall("SELECT * FROM education WHERE id = ?", (edu_id,))
    if not row:
        raise HTTPException(404)
    return _row_to_edu(row[0])


@router.delete("/{edu_id}", status_code=204)
async def delete_education(edu_id: int, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM education WHERE id = ?", (edu_id,))
    await db.commit()
