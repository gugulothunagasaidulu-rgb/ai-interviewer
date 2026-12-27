import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.core.config import PROJECT_DIR, settings
from app.core.security import safe_filename
from app.models.candidate import Candidate
from app.models.database import get_db
from app.models.interview import Resume
from app.services.pdf_service import PDFProcessingError, extract_text, validate_pdf
from app.services.resume_service import ResumeService

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("/upload")
async def upload_resume(
    candidate_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    if not candidate:
        raise HTTPException(404, "Candidate not found")

    size_limit = settings.max_resume_size_mb * 1024 * 1024
    upload_dir = PROJECT_DIR / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    storage_name = safe_filename(file.filename or "resume.pdf")
    path = upload_dir / storage_name
    content = await file.read()
    if len(content) > size_limit:
        raise HTTPException(413, f"PDF exceeds the {settings.max_resume_size_mb} MB limit")
    path.write_bytes(content)

    try:
        validate_pdf(path, file.content_type or "", size_limit)
        text = extract_text(path)
    except PDFProcessingError as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(400, str(exc)) from exc

    resume_id = f"resume_{uuid.uuid4().hex}"
    resume = Resume(
        id=resume_id,
        candidate_id=candidate_id,
        file_name=file.filename or "resume.pdf",
        storage_key=str(path),
        extracted_text=text,
        profile_json={},
        processing_status="pending",
    )
    db.add(resume)
    db.commit()

    profile = await ResumeService().analyze(text, candidate.name, candidate.target_role)
    resume.profile_json = profile.model_dump()
    resume.processing_status = "completed"
    db.commit()
    db.refresh(resume)
    return {"id": resume.id, "processing_status": resume.processing_status, "profile": resume.profile_json}


@router.get("/{resume_id}")
def get_resume(resume_id: str, db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(404, "Resume not found")
    return {"id": resume.id, "file_name": resume.file_name, "processing_status": resume.processing_status, "profile": resume.profile_json}


@router.patch("/{resume_id}")
def update_resume(resume_id: str, profile: dict, db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(404, "Resume not found")
    resume.profile_json.update(profile)
    db.commit()
    db.refresh(resume)
    return {"id": resume.id, "processing_status": resume.processing_status, "profile": resume.profile_json}
