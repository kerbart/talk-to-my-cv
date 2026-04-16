from fastapi import APIRouter, Depends
import aiosqlite
from database import get_db

router = APIRouter(prefix="/api/public", tags=["public"])


@router.get("/cv")
async def get_public_cv(db: aiosqlite.Connection = Depends(get_db)):
    from routes_profile import get_profile
    from routes_skills import list_categories
    from routes_education import list_education
    from routes_experience import list_experiences
    from routes_projects import list_projects

    profile = await get_profile(db)
    skills = await list_categories(db)
    education = await list_education(db)
    experiences = await list_experiences(db)
    projects = await list_projects(db)

    return {
        "profile": profile,
        "skill_categories": skills,
        "education": education,
        "experiences": experiences,
        "projects": projects,
    }
