import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str
    environment: str
    cors_origins: tuple[str, ...]
    openai_api_key: str | None
    openai_model: str
    openai_base_url: str
    ollama_base_url: str
    ollama_model: str
    database_url: str
    request_timeout_seconds: float
    max_request_body_bytes: int
    rate_limit_per_minute: int
    session_secret: str
    session_ttl_hours: int
    cookie_secure: bool
    cookie_samesite: str
    mlflow_tracking_uri: str
    mlflow_experiment: str
    otel_service_name: str


@lru_cache
def get_settings() -> Settings:
    cors_raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    )
    return Settings(
        app_name=os.getenv("APP_NAME", "NEXUS LAB"),
        environment=os.getenv("ENVIRONMENT", "development"),
        cors_origins=tuple(
            origin.strip() for origin in cors_raw.split(",") if origin.strip()
        ),
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        openai_base_url=os.getenv(
            "OPENAI_BASE_URL", "https://api.openai.com/v1"
        ).rstrip("/"),
        ollama_base_url=os.getenv(
            "OLLAMA_BASE_URL", "http://localhost:11434"
        ).rstrip("/"),
        ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2"),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./nexus_lab.db"),
        request_timeout_seconds=float(
            os.getenv("REQUEST_TIMEOUT_SECONDS", "30")
        ),
        max_request_body_bytes=int(
            os.getenv("MAX_REQUEST_BODY_BYTES", "1000000")
        ),
        rate_limit_per_minute=int(
            os.getenv("RATE_LIMIT_PER_MINUTE", "60")
        ),
        session_secret=os.getenv("SESSION_SECRET", "development-only-change-me"),
        session_ttl_hours=int(os.getenv("SESSION_TTL_HOURS", "12")),
        cookie_secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        cookie_samesite=os.getenv("COOKIE_SAMESITE", "lax").lower(),
        mlflow_tracking_uri=os.getenv("MLFLOW_TRACKING_URI", "sqlite:///./mlflow.db"),
        mlflow_experiment=os.getenv("MLFLOW_EXPERIMENT", "nexus-lab"),
        otel_service_name=os.getenv("OTEL_SERVICE_NAME", "nexus-lab-backend"),
    )
