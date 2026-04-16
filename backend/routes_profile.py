from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db
from models import ProfileUpdate, ProfileOut

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("", response_model=ProfileOut)
async def get_profile(db: aiosqlite.Connection = Depends(get_db)):
    row = await db.execute_fetchall("SELECT * FROM profile WHERE id = 1")
    if not row:
        return ProfileOut()
    r = row[0]
    return ProfileOut(**{k: r[k] for k in r.keys()})


@router.put("", response_model=ProfileOut)
async def update_profile(data: ProfileUpdate, db: aiosqlite.Connection = Depends(get_db)):
    fields = data.model_dump()
    sets = ", ".join(f"{k} = ?" for k in fields)
    vals = list(fields.values())
    await db.execute(
        f"UPDATE profile SET {sets}, updated_at = CURRENT_TIMESTAMP WHERE id = 1",
        vals,
    )
    await db.commit()
    return await get_profile(db)
