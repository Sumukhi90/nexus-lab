import asyncio
import httpx

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.database import get_db
from app.db.models import Experiment, ExperimentRun
from app.schemas.arena import ArenaRequest, ArenaResponse, SavedArenaComparison, TokenUsage
from app.services.providers.demo import DemoAdapter
from app.services.providers.ollama import OllamaAdapter
from app.services.providers.openai import OpenAIAdapter
from app.core.auth import require_user
from app.db.models import User
from app.services.mlflow_tracking import log_experiment_run

router = APIRouter(tags=["model-arena"])


@router.get("/arena/providers")
def arena_providers() -> dict[str, list[dict[str, object]]]:
    settings = get_settings()
    ollama_available = False
    try:
        with httpx.Client(timeout=1.5) as client:
            response = client.get(f"{settings.ollama_base_url}/api/tags")
            ollama_available = response.status_code == 200
    except httpx.HTTPError:
        ollama_available = False
    return {
        "providers": [
            {
                "id": "demo",
                "name": "Deterministic Demo",
                "model": "deterministic-synthetic-v1",
                "available": True,
                "synthetic": True,
            },
            {
                "id": "openai",
                "name": "OpenAI",
                "model": settings.openai_model,
                "available": bool(settings.openai_api_key),
                "synthetic": False,
            },
            {
                "id": "ollama",
                "name": "Ollama",
                "model": settings.ollama_model,
                "available": ollama_available,
                "synthetic": False,
            },
        ]
    }


@router.post("/arena/compare", response_model=list[ArenaResponse])
async def compare_models(request: ArenaRequest) -> list[ArenaResponse]:
    settings = get_settings()
    adapters = {
        "demo": DemoAdapter(),
        "openai": OpenAIAdapter(settings),
        "ollama": OllamaAdapter(settings),
    }
    results = await asyncio.gather(
        *(adapters[provider].generate(request.prompt) for provider in request.providers)
    )

    return [
        ArenaResponse(
            provider=result.provider,
            model=result.model,
            output=result.output,
            latency_ms=round(result.latency_ms, 2),
            token_usage=(
                TokenUsage(
                    input=result.input_tokens,
                    output=result.output_tokens,
                    total=result.total_tokens,
                )
                if any(
                    token is not None
                    for token in (
                        result.input_tokens,
                        result.output_tokens,
                        result.total_tokens,
                    )
                )
                else None
            ),
            estimated_cost_usd=result.estimated_cost_usd,
            error=result.error,
            synthetic=result.provider == "demo",
        )
        for result in results
    ]


@router.post("/arena/save")
def save_comparison(
    request: SavedArenaComparison,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> dict:
    existing = db.query(Experiment).join(ExperimentRun).filter(
        Experiment.name == request.name,
        ExperimentRun.prompt == request.prompt,
        Experiment.owner_id == user.id,
    ).first()
    if existing is not None:
        return {
            "experiment_id": existing.id,
            "name": existing.name,
            "saved_runs": len(existing.runs),
            "duplicate": True,
        }
    experiment = Experiment(
        name=request.name,
        description="Saved from the Model Arena",
        configuration={"prompt": request.prompt},
        dataset_version="ad-hoc-comparison-v1",
        owner_id=user.id,
    )
    db.add(experiment)
    db.flush()

    for result in request.results:
        db.add(
            ExperimentRun(
                experiment_id=experiment.id,
                provider=result.provider,
                model=result.model,
                prompt=request.prompt,
                output=result.output,
                status="error" if result.error else "completed",
                error=result.error,
                latency_ms=result.latency_ms,
                input_tokens=result.token_usage.input if result.token_usage else None,
                output_tokens=result.token_usage.output if result.token_usage else None,
                total_tokens=result.token_usage.total if result.token_usage else None,
                estimated_cost_usd=result.estimated_cost_usd,
                metrics={},
            )
        )
    db.commit()
    db.refresh(experiment)
    mlflow_status = log_experiment_run(
        name=experiment.name,
        configuration={"prompt": request.prompt},
        dataset_version=experiment.dataset_version,
        seed=None,
        runs=[
            {
                "provider": result.provider,
                "latency_ms": result.latency_ms,
                "estimated_cost_usd": result.estimated_cost_usd,
                "synthetic": result.provider == "demo",
            }
            for result in request.results
        ],
    )
    return {
        "experiment_id": experiment.id,
        "name": experiment.name,
        "saved_runs": len(request.results),
        "mlflow": mlflow_status,
    }
