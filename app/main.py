from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.core.config import BASE_DIR, settings
from app.models.database import Base, engine
from app.models import candidate, interview, answer
from app.api.candidate import router as candidate_router
from app.api.resume import router as resume_router
from app.api.interview import router as interview_router
from app.api.avatar import router as avatar_router
from app.api.report import router as report_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0",
    description="Resume-aware, rubric-based mock interview platform",
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app.include_router(candidate_router)
app.include_router(resume_router)
app.include_router(interview_router)
app.include_router(avatar_router)
app.include_router(report_router)


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"app_name": settings.app_name},
    )


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
