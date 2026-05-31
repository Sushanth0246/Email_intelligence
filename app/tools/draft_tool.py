"""Tool: generate a draft reply for a classified email via google-genai SDK."""

from __future__ import annotations

import logging

import google.generativeai as genai

from app.core.config import Settings
from app.core.parsing import parse_llm_json
from app.core.prompts import DRAFT_REPLY_PROMPT
from app.models.schemas import Classification, DraftReply, EmailMessage

logger = logging.getLogger(__name__)


class DraftTool:
    """SRP: draft-reply generation only."""

    def __init__(self, settings: Settings) -> None:
        genai.configure(api_key=settings.gemini_api_key)
        self._model = genai.GenerativeModel(
            model_name=settings.chat_model,
            generation_config={"temperature": 0.7},
        )

    def run(self, email: EmailMessage, classification: Classification) -> DraftReply:
        prompt = DRAFT_REPLY_PROMPT.format(
            intent=classification.intent,
            urgency=classification.urgency,
            subject=email.subject,
            body=email.body,
        )
        try:
            response = self._model.generate_content(prompt)
            raw = response.text or ""
            data = parse_llm_json(raw)
        except Exception as exc:
            logger.error("DraftTool failed: %s", exc)
            data = {
                "subject": f"Re: {email.subject}",
                "body": "Thank you for your email. We will get back to you shortly.",
                "tone": "neutral",
            }
        return DraftReply(email_id=email.id, **data)
