import uuid

from app.core.config import settings


def create_avatar_session(interview_id: str) -> dict:
    if not settings.beyond_presence_api_key:
        return {
            "configured": False,
            "session_id": None,
            "message": "Beyond Presence is not configured. Text mode remains available.",
        }
    return {
        "configured": True,
        "session_id": f"avatar_{uuid.uuid4().hex}",
        "interview_id": interview_id,
        "avatar_id": settings.beyond_presence_avatar_id,
        "message": "Avatar provider session created.",
    }
