import asyncio

from app.services.evaluation_service import EvaluationService


def test_fallback_evaluation_returns_scores_and_feedback():
    evaluation = asyncio.run(EvaluationService().evaluate(
        "Explain dependency injection",
        "technical",
        "Dependency injection gives an object its dependencies instead of creating them internally.",
    ))
    assert 0 <= evaluation["score"] <= 100
    assert set(evaluation["rubric"]) == {"relevance", "technical_accuracy", "clarity", "depth"}
    assert evaluation["strengths"]
    assert evaluation["improvements"]
