"""Shared utility for robustly parsing JSON from LLM output."""

from __future__ import annotations

import json
import re


def parse_llm_json(raw: str) -> dict:
    """Strip markdown fences and parse JSON from LLM output.

    Gemini often wraps JSON in ```json ... ``` despite being told not to.
    This handles all common variants:
      - ```json { ... } ```
      - ``` { ... } ```
      - plain { ... }
    """
    raw = raw.strip()
    # Strip opening fence: ```json or ```
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    # Strip closing fence
    raw = re.sub(r"\s*```$", "", raw)
    raw = raw.strip()

    if not raw:
        raise ValueError("LLM returned empty response after stripping fences")

    return json.loads(raw)