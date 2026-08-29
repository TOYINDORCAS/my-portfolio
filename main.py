import copy
import json
from pathlib import Path
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy import create_engine, Column, Integer, String, Text, Boolean, JSON
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqladmin import Admin, ModelView

# --------------------------------------------------------------------
# Base Setup & Database Configuration
# --------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{BASE_DIR}/portfolio.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

app = FastAPI(title="Portfolio")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --------------------------------------------------------------------
# SQLAlchemy Database Models
# --------------------------------------------------------------------
class ProfileModel(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="Toyin Dorcas Aluko")
    first_name = Column(String, default="Toyin")
    roles = Column(JSON, default=list)       # JSON list of strings
    intro = Column(Text)
    email = Column(String)
    github = Column(String)
    linkedin = Column(String)
    location = Column(String)
    about = Column(JSON, default=list)       # JSON list of paragraphs
    skills = Column(JSON, default=dict)      # JSON dictionary of categories

class ProjectModel(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    date = Column(String, default="2026")
    description = Column(Text, nullable=False)
    stack = Column(JSON, default=list)
    link = Column(String, default="#")
    featured = Column(Boolean, default=False)

Base.metadata.create_all(bind=engine)

# --------------------------------------------------------------------
# SQLAdmin Views
# --------------------------------------------------------------------
admin = Admin(app, engine)

class ProfileAdmin(ModelView, model=ProfileModel):
    column_list = [ProfileModel.id, ProfileModel.name, ProfileModel.email]
    form_columns = [
        "name", "first_name", "roles", "intro", 
        "email", "github", "linkedin", "location", 
        "about", "skills"
    ]
    name = "Profile"
    name_plural = "Profiles"

class ProjectAdmin(ModelView, model=ProjectModel):
    column_list = [ProjectModel.id, ProjectModel.title, ProjectModel.featured, ProjectModel.date]
    form_columns = ["title", "date", "description", "stack", "link", "featured"]
    name = "Project"
    name_plural = "Projects"

admin.add_view(ProfileAdmin)
admin.add_view(ProjectAdmin)

# --------------------------------------------------------------------
# Robust Data Parsers for SQLAdmin Edits
# --------------------------------------------------------------------
CV_PATH = BASE_DIR / "static" / "files" / "Toyin_CV.pdf"

# --------------------------------------------------------------------
# Helper Functions
# --------------------------------------------------------------------
def parse_json_field(raw_data: Any, default_factory):
    """Recursively parse JSON strings or return default if empty/invalid."""
    if raw_data is None:
        return default_factory()
    if isinstance(raw_data, str):
        try:
            parsed = json.loads(raw_data)
            return parse_json_field(parsed, default_factory)
        except (json.JSONDecodeError, TypeError):
            return default_factory()
    return raw_data

def parse_about_field(raw_about: Any) -> List[str]:
    """Parses JSON list, JSON string, or multiline text into a list of paragraph strings."""
    if not raw_about:
        return []
    
    if isinstance(raw_about, list):
        return [str(p) for p in raw_about if str(p).strip()]
        
    if isinstance(raw_about, str):
        try:
            parsed = json.loads(raw_about)
            if isinstance(parsed, list):
                return [str(p) for p in parsed if str(p).strip()]
            if isinstance(parsed, str):
                return [p.strip() for p in parsed.split("\n\n") if p.strip()]
        except (json.JSONDecodeError, TypeError):
            pass
        
        paragraphs = [p.strip() for p in raw_about.split("\n\n") if p.strip()]
        if len(paragraphs) == 1 and "\n" in paragraphs[0]:
            paragraphs = [p.strip() for p in paragraphs[0].split("\n") if p.strip()]
        return paragraphs
        
    return []

def get_latest_profile(db: Session) -> Optional[ProfileModel]:
    profile = db.query(ProfileModel).order_by(ProfileModel.id.desc()).first()
    if profile and not profile.github:
        profile.github = "https://github.com/TOYINDORCAS"
    if profile and not profile.linkedin:
        profile.linkedin = "https://linkedin.com/in/TOYIN-DORCAS"
    return profile

# --------------------------------------------------------------------
# Dynamic Route Definitions
# --------------------------------------------------------------------
@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    profile_data = get_latest_profile(db)
    roles_list = []
    
    if profile_data and profile_data.roles:
        roles_list = parse_json_field(profile_data.roles, list)
        
    featured_projects = db.query(ProjectModel).filter(ProjectModel.featured == True).all()
    
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"profile": profile_data, "roles": roles_list, "featured": featured_projects}
    )

@app.get("/projects")
def projects_page(request: Request, db: Session = Depends(get_db)):
    profile_data = get_latest_profile(db)
    all_projects = db.query(ProjectModel).all()
    
    return templates.TemplateResponse(
        request=request,
        name="projects.html",
        context={"profile": profile_data, "projects": all_projects}
    )

@app.get("/about")
def about_page(request: Request, db: Session = Depends(get_db)):
    profile_data = get_latest_profile(db)
    about_paragraphs = parse_about_field(profile_data.about if profile_data else None)

    return templates.TemplateResponse(
        request=request,
        name="about.html",
        context={"profile": profile_data, "about": about_paragraphs}
    )

@app.get("/skills")
def get_skills_page(request: Request, db: Session = Depends(get_db)):
    profile_data = get_latest_profile(db)
    skills_data = parse_json_field(profile_data.skills if profile_data else None, dict)
        
    return templates.TemplateResponse(
        request=request,
        name="skills.html",
        context={"profile": profile_data, "skills": skills_data}
    )
    
@app.get("/contact")
def contact_page(request: Request, db: Session = Depends(get_db)):
    profile_data = get_latest_profile(db)
    return templates.TemplateResponse(
        request=request,
        name="contact.html",
        context={"profile": profile_data}
    )

@app.get("/cv")
def download_cv():
    if not CV_PATH.is_file():
        raise HTTPException(status_code=404, detail="CV file not found")
        
    return FileResponse(
        path=CV_PATH,
        filename="Toyin_CV.pdf",
        media_type="application/pdf",
    )