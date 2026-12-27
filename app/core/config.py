from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Interviewer"
    app_env: str = "development"
    secret_key: str = "development-only-change-me"
    database_url: str = "sqlite:///./ai_interviewer.db"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    beyond_presence_api_key: str = ""
    beyond_presence_avatar_id: str = ""
    max_resume_size_mb: int = 5
    max_interview_questions: int = 9

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
BASE_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = Path(__file__).resolve().parents[2]
