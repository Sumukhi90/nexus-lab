import json
import csv
import io
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from fastapi import Depends
from app.core.auth import require_user
from app.db.models import User

from app.services.evaluation import exact_match, token_overlap
from app.core.config import get_settings

router = APIRouter(tags=["benchmarks"])
DATASET_PATH = Path(__file__).resolve().parents[3] / "datasets" / "example_benchmark.jsonl"


@router.get("/benchmarks")
def list_benchmarks() -> dict[str, object]:
    if not DATASET_PATH.exists():
        raise HTTPException(status_code=500, detail="Example benchmark dataset is missing.")
    cases = []
    with DATASET_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                case = json.loads(line)
                cases.append(
                    {
                        "id": case["id"],
                        "category": case["category"],
                        "prompt": case["prompt"],
                        "has_expected_answer": bool(case.get("expected_answer")),
                        "failure_type": case["failure_type"],
                    }
                )
    return {
        "dataset": "NEXUS LAB Example Benchmark",
        "synthetic": True,
        "count": len(cases),
        "cases": cases,
    }


@router.post("/benchmarks/run-demo")
def run_demo_benchmark() -> dict[str, object]:
    if not DATASET_PATH.exists():
        raise HTTPException(status_code=500, detail="Example benchmark dataset is missing.")
    results = []
    with DATASET_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            case = json.loads(line)
            demonstration_answer = (
                "This is a [DEMO] placeholder, not a model-generated answer."
            )
            results.append(
                {
                    "id": case["id"],
                    "category": case["category"],
                    "answer": demonstration_answer,
                    "exact_match": exact_match(
                        demonstration_answer, case["expected_answer"]
                    ).score,
                    "reference_overlap": token_overlap(
                        demonstration_answer, case["reference"]
                    ).score,
                }
            )
    return {
        "run_type": "deterministic_demo",
        "synthetic": True,
        "limitations": "Demo benchmark answers are placeholders; no real model was called.",
        "results": results,
    }


@router.post("/benchmarks/import")
async def import_benchmark(
    file: UploadFile = File(...),
    user: User = Depends(require_user),
) -> dict[str, object]:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".json", ".jsonl", ".csv"}:
        raise HTTPException(
            status_code=415,
            detail="Supported benchmark formats are JSON, JSONL, and CSV.",
        )

    content_bytes = await file.read()
    if len(content_bytes) > get_settings().max_request_body_bytes:
        raise HTTPException(status_code=413, detail="The uploaded dataset exceeds the configured size limit.")
    try:
        content = content_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=422, detail="The uploaded file must be UTF-8 text.")
    cases: list[dict] = []
    try:
        if suffix == ".csv":
            cases = [dict(row) for row in csv.DictReader(io.StringIO(content))]
        elif suffix == ".jsonl":
            cases = [json.loads(line) for line in content.splitlines() if line.strip()]
        else:
            parsed = json.loads(content)
            cases = parsed if isinstance(parsed, list) else parsed.get("cases", [])
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=422,
            detail=f"The uploaded file is not valid JSON: {exc.msg}",
        )

    if not cases:
        raise HTTPException(status_code=422, detail="The uploaded dataset has no cases.")

    invalid = [
        index + 1
        for index, case in enumerate(cases)
        if not case.get("prompt")
    ]
    if invalid:
        raise HTTPException(
            status_code=422,
            detail=f"Cases without a prompt: {invalid}",
        )
    return {
        "filename": file.filename,
        "version": "imported-unversioned",
        "count": len(cases),
        "cases": cases,
        "synthetic": False,
        "limitations": "Imported data is user-provided; provenance and quality are not verified.",
    }


@router.get("/benchmarks/export/csv")
def export_demo_benchmark_csv() -> StreamingResponse:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "category", "prompt", "expected_answer", "reference", "failure_type"])
    with DATASET_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                case = json.loads(line)
                writer.writerow([
                    case["id"],
                    case["category"],
                    case["prompt"],
                    case["expected_answer"],
                    case["reference"],
                    case["failure_type"],
                ])
    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="nexus_example_benchmark.csv"'},
    )
