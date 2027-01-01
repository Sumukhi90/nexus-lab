import time
import asyncio

import httpx

from app.core.config import Settings
from app.services.providers.base import NormalizedResponse


class OpenAIAdapter:
    provider = "openai"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = settings.openai_model

    async def generate(self, prompt: str) -> NormalizedResponse:
        if not self.settings.openai_api_key:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=0,
                error="OPENAI_API_KEY is not configured.",
            )

        started = time.perf_counter()
        headers = {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
        }
        try:
            async with httpx.AsyncClient(
                timeout=self.settings.request_timeout_seconds
            ) as client:
                last_status_error: httpx.HTTPStatusError | None = None
                for attempt in range(2):
                    try:
                        response = await client.post(
                            f"{self.settings.openai_base_url}/chat/completions",
                            headers=headers,
                            json=payload,
                        )
                        response.raise_for_status()
                        data = response.json()
                        break
                    except httpx.HTTPStatusError as exc:
                        last_status_error = exc
                        if exc.response.status_code not in {429, 500, 502, 503, 504} or attempt == 1:
                            raise
                        await asyncio.sleep(0.25 * (attempt + 1))
                else:
                    raise last_status_error
        except httpx.TimeoutException:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=(time.perf_counter() - started) * 1000,
                error="The OpenAI request timed out.",
            )
        except httpx.HTTPStatusError as exc:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=(time.perf_counter() - started) * 1000,
                error=f"OpenAI returned HTTP {exc.response.status_code}.",
            )
        except httpx.HTTPError as exc:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=(time.perf_counter() - started) * 1000,
                error=f"OpenAI request failed: {exc.__class__.__name__}.",
            )

        usage = data.get("usage") or {}
        return NormalizedResponse(
            provider=self.provider,
            model=data.get("model", self.model),
            output=data["choices"][0]["message"]["content"],
            latency_ms=(time.perf_counter() - started) * 1000,
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
        )
