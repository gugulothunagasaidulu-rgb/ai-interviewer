from sqlalchemy import String, Integer, Float, DateTime, Boolean, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.models.database import Base, utcnow


class Resume(Base):
    __tablename__ = "resumes"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    file_name: Mapped[str] = mapped_column(String(255))
    storage_key: Mapped[str] = mapped_column(String(255))
    extracted_text: Mapped[str] = mapped_column(Text)
    profile_json: Mapped[dict] = mapped_column(JSON, default=dict)
    processing_status: Mapped[str] = mapped_column(String(20), default="pending")
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), default=utcnow)


class Interview(Base):
    __tablename__ = "interviews"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    candidate_id: Mapped[str] = mapped_column(ForeignKey("candidates.id"))
    resume_id: Mapped[str] = mapped_column(ForeignKey("resumes.id"))
    mode: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(20), default="created")
    current_question_index: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=True)
    overall_score: Mapped[float] = mapped_column(Float, nullable=True)
