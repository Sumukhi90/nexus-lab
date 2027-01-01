import asyncio
import hashlib
import time

from app.services.providers.base import NormalizedResponse


class DemoAdapter:
    provider = "demo"
    model = "deterministic-synthetic-v1"

    async def generate(self, prompt: str) -> NormalizedResponse:
        started = time.perf_counter()
        await asyncio.sleep(0.05)
        digest = hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12]
        output = (
            "[DEMO PROVIDER - SYNTHETIC RESPONSE] "
            f"This response demonstrates the NEXUS LAB interface for prompt "
            f"{digest}. It does not represent a real model answer."
        )
        return NormalizedResponse(
            provider=self.provider,
            model=self.model,
            output=output,
            latency_ms=(time.perf_counter() - started) * 1000,
            input_tokens=len(prompt.split()),
            output_tokens=len(output.split()),
            total_tokens=len(prompt.split()) + len(output.split()),
            estimated_cost_usd=0.0,
        )
