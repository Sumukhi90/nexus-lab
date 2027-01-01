import asyncio
import httpx
from dataclasses import replace

from app.core.config import get_settings
from app.services.providers.openai import OpenAIAdapter
from app.services.providers.ollama import OllamaAdapter


def test_openai_unconfigured_is_normalized_error() -> None:
    settings = replace(get_settings(), openai_api_key=None)
    result = asyncio.run(OpenAIAdapter(settings).generate("test"))

    assert result.output is None
    assert "OPENAI_API_KEY" in result.error


def test_ollama_timeout_is_normalized(monkeypatch) -> None:
    settings = get_settings()
    adapter = OllamaAdapter(settings)

    class TimeoutClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, *args, **kwargs):
            raise httpx.TimeoutException("timeout")

    monkeypatch.setattr(httpx, "AsyncClient", lambda *args, **kwargs: TimeoutClient())
    result = asyncio.run(adapter.generate("test"))

    assert result.output is None
    assert "timed out" in result.error
