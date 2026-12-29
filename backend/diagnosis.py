"""Shared read-only diagnosis for the CLI and HTTP handlers."""

import httpx

from backend.agent import run
from backend.config import Settings
from backend.llm import LLMClient


def diagnose(
    question: str, *, settings: Settings, max_steps: int = 5, max_calls: int = 2
) -> str:
    with httpx.Client(timeout=httpx.Timeout(120, connect=15)) as http:
        client = LLMClient(http, settings)
        answer = run(client.chat, question, max_steps=max_steps, max_calls=max_calls)
    return answer.replace(settings.api_key, "[redacted]")
