from app.services.resume_service import ResumeService


def test_resume_fallback_does_not_invent_skills():
    import asyncio
    profile = asyncio.run(ResumeService().analyze("A short resume summary.", "Alex", "Python Developer"))
    assert profile.candidate_name == "Alex"
    assert profile.projects == []
    assert profile.experience == []
