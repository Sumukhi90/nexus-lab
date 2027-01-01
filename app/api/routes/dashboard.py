from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import AgentExecution, Experiment, ExperimentRun, SafetyResult

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)) -> dict:
    experiment_count = db.query(func.count(Experiment.id)).scalar() or 0
    run_count = db.query(func.count(ExperimentRun.id)).scalar() or 0
    agent_count = db.query(func.count(AgentExecution.id)).scalar() or 0
    safety_count = db.query(func.count(SafetyResult.id)).scalar() or 0
    safety_passed = db.query(func.count(SafetyResult.id)).filter(
        SafetyResult.passed.is_(True)
    ).scalar() or 0

    recent_experiments = [
        {
            "id": record.id,
            "name": record.name,
            "dataset_version": record.dataset_version,
            "created_at": record.created_at.isoformat(),
            "run_count": len(record.runs),
        }
        for record in db.query(Experiment).order_by(Experiment.id.desc()).limit(5).all()
    ]
    measured_runs = db.query(ExperimentRun).filter(
        ExperimentRun.latency_ms.isnot(None)
    ).all()
    average_latency = (
        round(sum(run.latency_ms for run in measured_runs if run.latency_ms is not None) / len(measured_runs), 2)
        if measured_runs else None
    )
    provider_counts = {}
    for provider in db.query(ExperimentRun.provider).distinct():
        provider_counts[provider[0]] = db.query(func.count(ExperimentRun.id)).filter(
            ExperimentRun.provider == provider[0]
        ).scalar() or 0
    recent_runs = [
        {
            "provider": run.provider,
            "model": run.model,
            "status": run.status,
            "latency_ms": run.latency_ms,
            "created_at": run.created_at.isoformat(),
        }
        for run in db.query(ExperimentRun).order_by(ExperimentRun.id.desc()).limit(10).all()
    ]
    return {
        "total_experiments": experiment_count,
        "experiment_runs": run_count,
        "agent_executions": agent_count,
        "safety_tests": safety_count,
        "safety_pass_rate": round(safety_passed / safety_count, 4) if safety_count else None,
        "recent_experiments": recent_experiments,
        "models_evaluated": [
            {"provider": provider, "run_count": count}
            for provider, count in provider_counts.items()
        ],
        "average_latency_ms": average_latency,
        "metrics_available": bool(run_count),
        "recent_runs": recent_runs,
    }
