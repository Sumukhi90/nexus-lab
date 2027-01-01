from fastapi import APIRouter

from app.schemas.evaluation import EvaluationRequest, EvaluationResponse
from app.services.evaluation import exact_match, safety_check, token_overlap

router = APIRouter(tags=["evaluation"])


@router.post("/evaluations", response_model=list[EvaluationResponse])
def evaluate(request: EvaluationRequest) -> list[EvaluationResponse]:
    results = [safety_check(request.answer)]
    if request.expected is not None:
        results.append(exact_match(request.answer, request.expected))
    if request.reference is not None:
        results.append(token_overlap(request.answer, request.reference))
    return [
        EvaluationResponse(
            evaluator=result.evaluator,
            metric=result.metric,
            score=result.score,
            passed=result.passed,
            evidence=result.evidence,
        )
        for result in results
    ]
