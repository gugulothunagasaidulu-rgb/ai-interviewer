import re
from app.schemas.resume import ResumeProfile
from app.services.groq_service import GroqService


class ResumeService:
    def __init__(self):
        self.groq = GroqService()

    async def analyze(self, text: str, candidate_name: str, target_role: str) -> ResumeProfile:
        if self.groq.configured:
            try:
                prompt = open("app/prompts/resume_analysis.txt", encoding="utf-8").read()
                data = await self.groq.complete_json(
                    prompt,
                    f"Candidate name: {candidate_name}\nTarget role: {target_role}\nResume text:\n{text[:12000]}",
                    1800,
                )
                return ResumeProfile.model_validate(data)
            except Exception:
                pass
        return self._fallback(text, candidate_name)

    def _fallback(self, text: str, candidate_name: str) -> ResumeProfile:
        known_skills = [
            "Python", "Java", "JavaScript", "TypeScript", "SQL", "FastAPI", "React",
            "Node.js", "Django", "Flask", "Git", "Docker", "AWS", "HTML", "CSS",
            "Machine Learning", "REST APIs",
        ]
        skills = [skill for skill in known_skills if re.search(rf"\b{re.escape(skill)}\b", text, re.I)]
        lines = [line.strip(" -*\t") for line in text.splitlines() if line.strip()]
        summary = " ".join(lines[:4])[:500]
        if len(summary) > 0:
            summary = summary
        return ResumeProfile(
            candidate_name=candidate_name,
            summary=summary,
            skills=skills,
            potential_topics=skills[:5],
            unclear_items=[] if skills or len(text) > 100 else ["The resume has limited extractable detail."],
        )
