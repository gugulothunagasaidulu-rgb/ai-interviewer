from pydantic import BaseModel, Field


class Evaluation(BaseModel):
    score: int = Field(ge=0, le=100)
    rubric: dict[str, int]
    strengths: list[str] = Field(default_factory=list)
    improvements: list[str] = Field(default_factory=list)
    topics_to_revise: list[str] = Field(default_factory=list)
