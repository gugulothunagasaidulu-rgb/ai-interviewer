from fastapi import APIRouter

from app.services.avatar_service import create_avatar_session

router = APIRouter(prefix="/api/avatar", tags=["avatar"])


@router.post("/session")
def create_session(payload: dict):
    return create_avatar_session(payload.get("interview_id", ""))


@router.delete("/session/{session_id}")
def end_session(session_id: str):
    return {"session_id": session_id, "status": "ended"}
