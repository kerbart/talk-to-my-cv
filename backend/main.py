from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from database import init_db
from auth import require_admin, ADMIN_PASSWORD
from routes_profile import router as profile_router
from routes_skills import router as skills_router
from routes_education import router as education_router
from routes_experience import router as experience_router
from routes_projects import router as projects_router
from routes_public import router as public_router
from routes_chat import router as chat_router
from routes_chat_admin import router as chat_admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    if ADMIN_PASSWORD == "my/iacv":
        print("\u26a0\ufe0f  ADMIN_PASSWORD is set to the default value. "
              "Please set a strong password via the ADMIN_PASSWORD env var.")
    await init_db()
    yield


app = FastAPI(title="CV Builder API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public routes — no auth
app.include_router(public_router)
app.include_router(chat_router)

# Admin routes — require HTTP Basic Auth
_admin_deps = [Depends(require_admin)]
app.include_router(profile_router, dependencies=_admin_deps)
app.include_router(skills_router, dependencies=_admin_deps)
app.include_router(education_router, dependencies=_admin_deps)
app.include_router(experience_router, dependencies=_admin_deps)
app.include_router(projects_router, dependencies=_admin_deps)
app.include_router(chat_admin_router, dependencies=_admin_deps)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
