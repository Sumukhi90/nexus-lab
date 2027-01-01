from dataclasses import dataclass


@dataclass(frozen=True)
class NormalizedResponse:
    provider: str
    model: str
    output: str | None
    latency_ms: float
    input_tokens: int | None = None
    output_tokens: int | None = None
    total_tokens: int | None = None
    estimated_cost_usd: float | None = None
    error: str | None = None
