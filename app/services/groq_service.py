import json
from typing import Any

from app.core.config import settings


class GroqService:
    def __init__(self):
        self.client = None
        if settings.groq_api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=settings.groq_api_key)
            except Exception:
                self.client = None

    @property
    def configured(self) -> bool:
        return self.client is not None

    async def complete_json(self, system: str, user: str, max_tokens: int = 1200) -> dict[str, Any]:
        if not self.client:
            raise RuntimeError("Groq is not configured")
        try:
            response = self.client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=0.2,
                max_tokens=max_tokens,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as exc:
            raise RuntimeError("The AI provider is temporarily unavailable") from exc
