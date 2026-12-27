from pydantic import BaseModel, Field
from typing import Literal


class InterviewCreate(BaseModel):
    candidate_id: str
    resume_id: str
    mode: Literal["text", "video"] = "text"


class AnswerSubmit(BaseModel):
    question_id: str
    answer_text: str = Field(min_length=1, max_length=10000)
