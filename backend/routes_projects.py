from fastapi import APIRouter, Depends, HTTPException
import aiosqlite
from database import get_db
from models import ProjectIn, ProjectOut, ProjectTechOut, ProjectFeatureOut

router = APIRouter(prefix="/api/projects", tags=["projects"])


async def _load_project(db: aiosqlite.Connection, pid: int) -> ProjectOut:
    rows = await db.execute_fetchall("SELECT * FROM project WHERE id = ?", (pid,))
    if not rows:
        raise HTTPException(404)
    p = rows[0]
    techs = await db.execute_fetchall("SELECT * FROM project_tech WHERE project_id = ?", (pid,))
    features = await db.execute_fetchall(
        "SELECT * FROM project_feature WHERE project_id = ? ORDER BY sort_order", (pid,)
    )
    return ProjectOut(
        id=p["id"], name=p["name"], tagline=p["tagline"], description=p["description"],
        url=p["url"], github_url=p["github_url"], category=p["category"],
        status=p["status"], sort_order=p["sort_order"],
        techs=[ProjectTechOut(id=t["id"], name=t["name"]) for t in techs],
        features=[ProjectFeatureOut(id=f["id"], description=f["description"],
                  sort_order=f["sort_order"]) for f in features],
    )


async def _save_sub(db: aiosqlite.Connection, pid: int, data: ProjectIn):
    await db.execute("DELETE FROM project_tech WHERE project_id = ?", (pid,))
    for t in data.techs:
        await db.execute("INSERT INTO project_tech (project_id, name) VALUES (?, ?)", (pid, t.name))
    await db.execute("DELETE FROM project_feature WHERE project_id = ?", (pid,))
    for f in data.features:
        await db.execute(
            "INSERT INTO project_feature (project_id, description, sort_order) VALUES (?, ?, ?)",
            (pid, f.description, f.sort_order),
        )


@router.get("", response_model=list[ProjectOut])
async def list_projects(db: aiosqlite.Connection = Depends(get_db)):
    rows = await db.execute_fetchall("SELECT id FROM project ORDER BY sort_order")
    return [await _load_project(db, r["id"]) for r in rows]


@router.get("/{pid}", response_model=ProjectOut)
async def get_project(pid: int, db: aiosqlite.Connection = Depends(get_db)):
    return await _load_project(db, pid)


@router.post("", response_model=ProjectOut, status_code=201)
async def create_project(data: ProjectIn, db: aiosqlite.Connection = Depends(get_db)):
    cur = await db.execute(
        """INSERT INTO project (name, tagline, description, url, github_url, category, status, sort_order)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (data.name, data.tagline, data.description, data.url, data.github_url,
         data.category, data.status, data.sort_order),
    )
    pid = cur.lastrowid
    await _save_sub(db, pid, data)
    await db.commit()
    return await _load_project(db, pid)


@router.put("/{pid}", response_model=ProjectOut)
async def update_project(pid: int, data: ProjectIn, db: aiosqlite.Connection = Depends(get_db)):
    existing = await db.execute_fetchall("SELECT id FROM project WHERE id = ?", (pid,))
    if not existing:
        raise HTTPException(404)
    await db.execute(
        """UPDATE project SET name=?, tagline=?, description=?, url=?, github_url=?,
           category=?, status=?, sort_order=? WHERE id=?""",
        (data.name, data.tagline, data.description, data.url, data.github_url,
         data.category, data.status, data.sort_order, pid),
    )
    await _save_sub(db, pid, data)
    await db.commit()
    return await _load_project(db, pid)


@router.delete("/{pid}", status_code=204)
async def delete_project(pid: int, db: aiosqlite.Connection = Depends(get_db)):
    await db.execute("DELETE FROM project WHERE id = ?", (pid,))
    await db.commit()
