import sqlite3
from pathlib import Path
import httpx

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, object]:
    settings = get_settings()
    database_status = "not_configured"

    if settings.database_url.startswith("sqlite:///"):
        raw_path = settings.database_url.removeprefix("sqlite:///")
        db_path = Path(raw_path)
        try:
            db_path.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(db_path) as connection:
                connection.execute("SELECT 1")
            database_status = "healthy"
        except sqlite3.Error:
            database_status = "unhealthy"
    else:
        database_status = "configured"

    ollama_status = "unavailable"
    try:
        with httpx.Client(timeout=2.0) as client:
            response = client.get(f"{settings.ollama_base_url}/api/tags")
            ollama_status = "available" if response.status_code == 200 else "unavailable"
    except httpx.HTTPError:
        ollama_status = "unavailable"

    return {
        "status": "healthy",
        "environment": settings.environment,
        "database": database_status,
        "providers": {
            "demo": "available",
            "openai": "configured" if settings.openai_api_key else "unconfigured",
            "ollama": ollama_status,
        },
        "integrations": {
            "mlflow": {
                "configured": bool(settings.mlflow_tracking_uri),
                "tracking_uri": settings.mlflow_tracking_uri if not settings.mlflow_tracking_uri.startswith("http") else "configured",
            },
            "opentelemetry": {
                "service_name": settings.otel_service_name,
                "instrumentation": "enabled",
            },
        },
    }
