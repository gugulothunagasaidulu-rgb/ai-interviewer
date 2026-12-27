import re
from app.services.groq_service import GroqService


class EvaluationService:
    def __init__(self):
        self.groq = GroqService()

    async def evaluate(self, question: str, category: str, answer: str) -> dict:
        if self.groq.configured:
            try:
                prompt_name = "behavioural_evaluation.txt" if category == "behavioural" else "technical_evaluation.txt"
                prompt = open(f"app/prompts/{prompt_name}", encoding="utf-8").read()
                data = await self.groq.complete_json(
                    prompt,
                    f"Question: {question}\nCategory: {category}\nCandidate answer: {answer}",
                    1000,
                )
                rubric = data["rubric"]
                score = round(sum(rubric.values()) / len(rubric))
                if category == "behavioural":
                    score = round(sum(rubric.values()) / len(rubric))
                else:
                    score = round(
                        rubric.get("relevance", 0) * 0.30
                        + rubric.get("technical_accuracy", 0) * 0.30
                        + rubric.get("clarity", 0) * 0.20
                        + rubric.get("depth", 0) * 0.20
                    )
                return {
                    "score": score,
                    "rubric": rubric,
                    "strengths": data.get("strengths", []),
                    "improvements": data.get("improvements", []),
                    "topics_to_revise": data.get("topics_to_revise", []),
                }
            except Exception:
                pass
        words = len(answer.split())
        length_score = min(100, words * 4)
        relevance = 75 if words >= 20 else max(35, words * 3)
        clarity = min(90, 45 + words * 2)
        depth = min(88, 35 + words * 2)
        accuracy = 70 if words >= 25 else 55
        if category == "behavioural":
            rubric = {
                "context": relevance,
                "action": depth,
                "result": clarity,
                "reflection": accuracy,
                "relevance": relevance,
            }
            score = round(sum(rubric.values()) / len(rubric))
        else:
            rubric = {
                "relevance": relevance,
                "technical_accuracy": accuracy,
                "clarity": clarity,
                "depth": depth,
            }
            score = round(relevance * 0.30 + accuracy * 0.30 + clarity * 0.20 + depth * 0.20)
        if words < 20:
            improvements = ["Add more specific detail and explain your reasoning."]
        else:
            improvements = ["Use a concrete example and connect it to a measurable outcome."]
        return {
            "score": score,
            "rubric": rubric,
            "strengths": ["You provided a response and addressed the interview topic."]
            if words >= 20 else ["You made a start; the answer needs more evidence."],
            "improvements": improvements,
            "topics_to_revise": [category.title(), "Answer structure"],
        }
