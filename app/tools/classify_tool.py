"""Tool: classify a single email's intent and urgency via google-genai SDK."""

from __future__ import annotations

import logging

import google.generativeai as genai

from app.core.config import Settings
from app.core.parsing import parse_llm_json
from app.core.prompts import CLASSIFY_PROMPT
from app.models.schemas import Classification

logger = logging.getLogger(__name__)


class ClassifyTool:
    """SRP: classification only."""

    def __init__(self, settings: Settings) -> None:
        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel(
            model_name=settings.chat_model,
            generation_config={"temperature": 0.0},
        )

    def run(self, email_body: str, email_subject: str) -> Classification:
        prompt = CLASSIFY_PROMPT.format(subject=email_subject, body=email_body)
        try:
            response = self._model.generate_content(prompt)
            raw = response.text or ""
            data = parse_llm_json(raw)
        except Exception as exc:
            logger.error("ClassifyTool failed: %s", exc)
            data = {"intent": "other", "urgency": "low", "confidence": 0.0}
        return Classification(**data)
