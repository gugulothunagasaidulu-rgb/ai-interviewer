from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.answer import Report
from app.models.database import get_db

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("")
def list_reports(db: Session = Depends(get_db)):
    reports = db.query(Report).order_by(Report.created_at.desc()).all()
    return [
        {"id": report.id, "interview_id": report.interview_id, "overall_score": report.overall_score}
        for report in reports
    ]
