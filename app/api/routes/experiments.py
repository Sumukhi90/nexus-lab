from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Experiment, ExperimentRun
from app.schemas.experiments import ExperimentCreate
from app.core.auth import require_user
from app.db.models import User
from app.services.mlflow_tracking import log_experiment_run

router = APIRouter(tags=["experiments"])


@router.post("/experiments")
def create_experiment(
    request: ExperimentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> dict:
    experiment = Experiment(**request.model_dump(), owner_id=user.id)
    db.add(experiment)
    db.commit()
    db.refresh(experiment)
    mlflow_status = log_experiment_run(
        name=experiment.name,
        configuration=experiment.configuration,
        dataset_version=experiment.dataset_version,
        seed=experiment.seed,
        runs=[],
    )
    return {
        "id": experiment.id,
        "name": experiment.name,
        "description": experiment.description,
        "configuration": experiment.configuration,
        "dataset_version": experiment.dataset_version,
        "seed": experiment.seed,
        "created_at": experiment.created_at.isoformat(),
        "mlflow": mlflow_status,
    }


@router.get("/experiments")
def list_experiments(
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> list[dict]:
    records = db.query(Experiment).filter(
        Experiment.owner_id == user.id
    ).order_by(Experiment.id.desc()).limit(100).all()
    return [
        {
            "id": record.id,
            "name": record.name,
            "description": record.description,
            "configuration": record.configuration,
            "dataset_version": record.dataset_version,
            "seed": record.seed,
            "run_count": len(record.runs),
            "created_at": record.created_at.isoformat(),
        }
        for record in records
    ]


@router.get("/experiments/{experiment_id}/export")
def export_experiment(
    experiment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> JSONResponse:
    experiment = db.query(Experiment).filter(
        Experiment.id == experiment_id,
        Experiment.owner_id == user.id,
    ).first()
    if experiment is None:
        return JSONResponse(
            status_code=404,
            content={"error": {"code": "NOT_FOUND", "message": "Experiment not found."}},
        )
    payload = {
        "name": experiment.name,
        "description": experiment.description,
        "configuration": experiment.configuration,
        "dataset_version": experiment.dataset_version,
        "seed": experiment.seed,
        "created_at": experiment.created_at.isoformat(),
        "runs": [
            {
                "provider": run.provider,
                "model": run.model,
                "prompt": run.prompt,
                "output": run.output,
                "status": run.status,
                "error": run.error,
                "latency_ms": run.latency_ms,
                "input_tokens": run.input_tokens,
                "output_tokens": run.output_tokens,
                "total_tokens": run.total_tokens,
                "estimated_cost_usd": run.estimated_cost_usd,
                "metrics": run.metrics,
                "created_at": run.created_at.isoformat(),
            }
            for run in experiment.runs
        ],
    }
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": f'attachment; filename="nexus-experiment-{experiment_id}.json"'},
    )
