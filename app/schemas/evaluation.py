from pydantic import BaseModel, Field


class EvaluationRequest(BaseModel):
    answer: str = Field(min_length=1, max_length=50_000)
    expected: str | None = Field(default=None, max_length=50_000)
    reference: str | None = Field(default=None, max_length=50_000)


class EvaluationResponse(BaseModel):
    evaluator: str
    metric: str
    score: float
    passed: bool
    evidence: str
