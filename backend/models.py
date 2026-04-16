from pydantic import BaseModel
from typing import Optional


# --- Profile ---

class ProfileUpdate(BaseModel):
    first_name: str = ""
    last_name: str = ""
    title: str = ""
    tagline: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    linkedin: str = ""
    github: str = ""
    website: str = ""
    photo_url: str = ""


class ProfileOut(ProfileUpdate):
    id: int = 1


# --- Skills ---

class SkillIn(BaseModel):
    name: str
    level: str = "confirmed"  # beginner, confirmed, expert
    is_highlight: bool = False
    sort_order: int = 0


class SkillOut(SkillIn):
    id: int
    category_id: int


class SkillCategoryIn(BaseModel):
    name: str
    sort_order: int = 0


class SkillCategoryOut(SkillCategoryIn):
    id: int
    skills: list[SkillOut] = []


# --- Education ---

class EducationIn(BaseModel):
    institution: str
    degree: str = ""
    field: str = ""
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    description: str = ""
    sort_order: int = 0


class EducationOut(EducationIn):
    id: int


# --- Experience (the big one) ---

class ExperienceRoleIn(BaseModel):
    role_type: str  # techlead, dev, sre, architect, scrum_master, po, other
    is_primary: bool = False


class ExperienceRoleOut(ExperienceRoleIn):
    id: int


class ExperienceContextIn(BaseModel):
    team_size: str = ""  # solo, small (2-5), medium (5-15), large (15+)
    methodology: str = ""  # scrum, kanban, safe, waterfall, other
    sector: str = ""  # finance, retail, telecom, health, energy, etc.
    description: str = ""


class ExperienceContextOut(ExperienceContextIn):
    id: int


class ExperienceMissionIn(BaseModel):
    description: str
    sort_order: int = 0


class ExperienceMissionOut(ExperienceMissionIn):
    id: int


class ExperienceTechIn(BaseModel):
    name: str


class ExperienceTechOut(ExperienceTechIn):
    id: int


class ExperienceSuccessIn(BaseModel):
    description: str
    impact: str = ""
    sort_order: int = 0


class ExperienceSuccessOut(ExperienceSuccessIn):
    id: int


class ExperienceIn(BaseModel):
    company: str
    client: str = ""
    start_date: str  # YYYY-MM
    end_date: Optional[str] = None  # YYYY-MM or null if current
    is_current: bool = False
    title: str = ""
    contract_type: str = "freelance"  # cdi, cdd, freelance, stage
    sort_order: int = 0
    notes: str = ""  # texte libre pour enrichissement RAG
    roles: list[ExperienceRoleIn] = []
    context: Optional[ExperienceContextIn] = None
    missions: list[ExperienceMissionIn] = []
    techs: list[ExperienceTechIn] = []
    successes: list[ExperienceSuccessIn] = []


class ExperienceOut(BaseModel):
    id: int
    company: str
    client: str
    start_date: str
    end_date: Optional[str]
    is_current: bool
    title: str
    contract_type: str
    sort_order: int
    notes: str = ""
    roles: list[ExperienceRoleOut] = []
    context: Optional[ExperienceContextOut] = None
    missions: list[ExperienceMissionOut] = []
    techs: list[ExperienceTechOut] = []
    successes: list[ExperienceSuccessOut] = []


# --- Projects ---

class ProjectTechIn(BaseModel):
    name: str


class ProjectTechOut(ProjectTechIn):
    id: int


class ProjectFeatureIn(BaseModel):
    description: str
    sort_order: int = 0


class ProjectFeatureOut(ProjectFeatureIn):
    id: int


class ProjectIn(BaseModel):
    name: str
    tagline: str = ""
    description: str = ""
    url: str = ""
    github_url: str = ""
    category: str = "side_project"  # side_project, open_source, infra, homelab
    status: str = "active"  # active, archived, wip
    sort_order: int = 0
    techs: list[ProjectTechIn] = []
    features: list[ProjectFeatureIn] = []


class ProjectOut(BaseModel):
    id: int
    name: str
    tagline: str
    description: str
    url: str
    github_url: str
    category: str
    status: str
    sort_order: int
    techs: list[ProjectTechOut] = []
    features: list[ProjectFeatureOut] = []


# --- Full CV export ---

class CVExport(BaseModel):
    profile: ProfileOut
    skill_categories: list[SkillCategoryOut] = []
    education: list[EducationOut] = []
    experiences: list[ExperienceOut] = []
    projects: list[ProjectOut] = []
