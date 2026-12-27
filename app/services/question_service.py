from app.services.groq_service import GroqService


class QuestionService:
    def __init__(self):
        self.groq = GroqService()

    async def create_plan(self, target_role: str, profile: dict) -> list[dict]:
        if self.groq.configured:
            try:
                prompt = open("app/prompts/question_generation.txt", encoding="utf-8").read()
                data = await self.groq.complete_json(
                    prompt,
                    f"Target role: {target_role}\nResume profile: {profile}",
                    2200,
                )
                questions = data.get("questions")
                if isinstance(questions, list) and len(questions) >= 9:
                    return [
                        {"text": q["text"], "category": q.get("category", "technical")}
                        for q in questions[:9]
                    ]
            except Exception:
                pass

        skills = ", ".join(profile.get("skills", [])[:5]) or "the technologies listed in the resume"
        projects = profile.get("projects", [])
        project_hint = projects[0].get("name", "one of your projects") if projects else "a project you have completed"
        return [
            {"text": f"Tell me about {project_hint} and your specific contribution.", "category": "project"},
            {"text": f"Why did you choose {skills} for {project_hint}, and what trade-offs did you consider?", "category": "project"},
            {"text": f"Explain the core concepts a {target_role} should use when solving a production issue.", "category": "technical"},
            {"text": f"How would you structure a small application using {skills}?", "category": "technical"},
            {"text": f"What is a common performance problem in a {target_role} project, and how would you diagnose it?", "category": "technical"},
            {"text": "A requirement changes near the deadline. How would you assess and communicate the impact?", "category": "problem-solving"},
            {"text": "How would you debug a situation where a feature works locally but fails in production?", "category": "problem-solving"},
            {"text": "Describe a time you had to explain a technical issue to a non-technical stakeholder.", "category": "behavioural"},
            {"text": "Tell me about a mistake or setback and what you learned from it.", "category": "behavioural"},
        ]
