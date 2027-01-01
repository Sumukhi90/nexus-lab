from typing import Literal

from pydantic import BaseModel, Field


class ArenaRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=50_000)
    providers: list[Literal["demo", "openai", "ollama"]] = Field(
        min_length=1, max_length=3
    )


class TokenUsage(BaseModel):
    input: int | None = None
    output: int | None = None
    total: int | None = None


class ArenaResponse(BaseModel):
    provider: str
    model: str
    output: str | None = None
    latency_ms: float
    token_usage: TokenUsage | None = None
    estimated_cost_usd: float | None = None
    error: str | None = None
    synthetic: bool = False


class SavedArenaComparison(BaseModel):
    name: str = Field(default="Model arena comparison", max_length=200)
    prompt: str = Field(min_length=1, max_length=50_000)
    results: list[ArenaResponse] = Field(min_length=1)
