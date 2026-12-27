import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.candidate import Candidate
from app.models.database import get_db
from app.schemas.candidate import CandidateCreate

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


@router.post("")
def create_candidate(payload: CandidateCreate, db: Session = Depends(get_db)):
    candidate = Candidate(id=f"candidate_{uuid.uuid4().hex}", name=payload.name, target_role=payload.target_role)
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return {"id": candidate.id, "name": candidate.name, "target_role": candidate.target_role}
