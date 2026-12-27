from pydantic import BaseModel, Field
from typing import Any


class Education(BaseModel):
    qualification: str = ""
    field: str = ""
    institution: str = ""


class Project(BaseModel):
    name: str = ""
    description: str = ""
    technologies: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    role: str = ""
    organization: str = ""
    description: str = ""


class ResumeProfile(BaseModel):
    candidate_name: str = ""
    summary: str = ""
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    potential_topics: list[str] = Field(default_factory=list)
    unclear_items: list[str] = Field(default_factory=list)
