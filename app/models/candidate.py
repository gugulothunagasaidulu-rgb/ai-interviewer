from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.models.database import Base, utcnow


class Candidate(Base):
    __tablename__ = "candidates"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    target_role: Mapped[str] = mapped_column(String(150))
    created_at: Mapped[object] = mapped_column(DateTime(timezone=True), default=utcnow)
