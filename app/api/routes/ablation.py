from fastapi import APIRouter

from app.services.agents import run_agent_workflow
from fastapi import Depends
from app.core.auth import require_user
from app.db.models import User

router = APIRouter(tags=["ablation"])


@router.post("/experiments/ablation/demo")
def demo_verification_ablation(user: User = Depends(require_user)) -> dict:
    prompt = "Explain why controlled AI reliability experiments should not claim unsupported improvements."
    with_verification = run_agent_workflow(prompt, verification_enabled=True)
    without_verification = run_agent_workflow(prompt, verification_enabled=False)
    return {
        "synthetic": True,
        "prompt": prompt,
        "configuration": {
            "provider": "demo",
            "workflow": "langgraph-four-stage",
            "seed": 42,
            "verification": "controlled_ablation",
        },
        "with_verification": {
            "output": with_verification["output"],
            "trace": with_verification["trace"],
            "verification": with_verification["verification"],
            "metrics": with_verification["metrics"],
        },
        "without_verification": {
            "output": without_verification["output"],
            "trace": without_verification["trace"],
            "verification": without_verification["verification"],
            "metrics": without_verification["metrics"],
        },
        "limitations": "Demo-only controlled comparison. It does not establish statistical significance or real-model reliability.",
    }
