from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import AgentExecution
from app.schemas.agents import AgentRequest
from app.services.agents import run_agent_workflow
from app.core.auth import require_user
from app.db.models import User

router = APIRouter(tags=["agent-studio"])


@router.post("/agents/run")
def run_agent(
    request: AgentRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> dict:
    result = run_agent_workflow(request.prompt, request.verification_enabled)
    record = AgentExecution(
        workflow="langgraph-four-stage",
        prompt=request.prompt,
        verification_enabled=request.verification_enabled,
        status="completed",
        final_output=result["output"],
        verification=result["verification"],
        trace={"nodes": result["trace"]},
        metrics=result["metrics"],
        owner_id=user.id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "workflow": record.workflow,
        "prompt": record.prompt,
        "verification_enabled": record.verification_enabled,
        "status": record.status,
        "final_output": record.final_output,
        "verification": record.verification,
        "trace": record.trace,
        "metrics": record.metrics,
    }


@router.get("/agents/history")
def agent_history(
    db: Session = Depends(get_db),
    user: User = Depends(require_user),
) -> list[dict]:
    records = db.query(AgentExecution).filter(
        AgentExecution.owner_id == user.id
    ).order_by(AgentExecution.id.desc()).limit(100).all()
    return [
        {
            "id": record.id,
            "workflow": record.workflow,
            "prompt": record.prompt,
            "verification_enabled": record.verification_enabled,
            "status": record.status,
            "final_output": record.final_output,
            "verification": record.verification,
            "trace": record.trace,
            "metrics": record.metrics,
            "created_at": record.created_at.isoformat(),
        }
        for record in records
    ]
