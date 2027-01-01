import time
import asyncio

import httpx

from app.core.config import Settings
from app.services.providers.base import NormalizedResponse


class OllamaAdapter:
    provider = "ollama"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model = settings.ollama_model

    async def generate(self, prompt: str) -> NormalizedResponse:
        started = time.perf_counter()
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        try:
            async with httpx.AsyncClient(
                timeout=self.settings.request_timeout_seconds
            ) as client:
                last_status_error: httpx.HTTPStatusError | None = None
                for attempt in range(2):
                    try:
                        response = await client.post(
                            f"{self.settings.ollama_base_url}/api/generate",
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
                error="The Ollama request timed out.",
            )
        except httpx.HTTPStatusError as exc:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=(time.perf_counter() - started) * 1000,
                error=f"Ollama returned HTTP {exc.response.status_code}.",
            )
        except httpx.HTTPError as exc:
            return NormalizedResponse(
                provider=self.provider,
                model=self.model,
                output=None,
                latency_ms=(time.perf_counter() - started) * 1000,
                error=f"Ollama request failed: {exc.__class__.__name__}.",
            )

        return NormalizedResponse(
            provider=self.provider,
            model=data.get("model", self.model),
            output=data.get("response"),
            latency_ms=(time.perf_counter() - started) * 1000,
            input_tokens=data.get("prompt_eval_count"),
            output_tokens=data.get("eval_count"),
            total_tokens=(
                (data.get("prompt_eval_count") or 0)
                + (data.get("eval_count") or 0)
                if data.get("prompt_eval_count") is not None
                and data.get("eval_count") is not None
                else None
            ),
        )
