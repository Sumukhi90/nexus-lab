from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import SafetyResult
from app.services.safety import run_safety_tests

router = APIRouter(tags=["safety-lab"])


@router.get("/safety/tests")
def safety_tests(db: Session = Depends(get_db)) -> dict:
    reports = run_safety_tests()
    for report in reports:
        db.add(
            SafetyResult(
                test_category=report["test_category"],
                test_name=report["test_name"],
                input_text=report["input"],
                output_text=report["output"],
                passed=report["passed"],
                evidence=report["evidence"],
                methodology=report["methodology"],
            )
        )
    db.commit()
    return {"synthetic": True, "count": len(reports), "tests": reports}


@router.get("/safety/history")
def safety_history(db: Session = Depends(get_db)) -> list[dict]:
    records = db.query(SafetyResult).order_by(SafetyResult.id.desc()).limit(100).all()
    return [
        {
            "id": record.id,
            "test_category": record.test_category,
            "test_name": record.test_name,
            "passed": record.passed,
            "evidence": record.evidence,
            "methodology": record.methodology,
            "created_at": record.created_at.isoformat(),
        }
        for record in records
    ]
