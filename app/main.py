from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.api.routes.arena import router as arena_router
from app.api.routes.auth import router as auth_router
from app.api.routes.ablation import router as ablation_router
from app.api.routes.agents import router as agents_router
from app.api.routes.benchmarks import router as benchmarks_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.evaluations import router as evaluations_router
from app.api.routes.experiments import router as experiments_router
from app.api.routes.health import router as health_router
from app.api.routes.safety import router as safety_router
from app.core.config import get_settings
from app.db.database import init_db
from app.core.middleware import SecurityHeadersMiddleware
from app.core.middleware import OriginValidationMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.core.request_limit import RequestSizeMiddleware
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider


settings = get_settings()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")


def create_app() -> FastAPI:
    init_db()
    application = FastAPI(
        title="NEXUS LAB",
        description="Multi-Model AI Reliability, Evaluation & Optimization Platform",
        version="0.2.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    provider = TracerProvider(
        resource=Resource.create({"service.name": settings.otel_service_name})
    )
    import opentelemetry.trace
    opentelemetry.trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(application)
    HTTPXClientInstrumentor().instrument()

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    application.add_middleware(SecurityHeadersMiddleware)
    application.add_middleware(OriginValidationMiddleware)
    application.add_middleware(RequestSizeMiddleware)
    application.add_middleware(RateLimitMiddleware)
    application.include_router(health_router, prefix="/api/v1")
    application.include_router(auth_router, prefix="/api/v1")
    application.include_router(arena_router, prefix="/api/v1")
    application.include_router(agents_router, prefix="/api/v1")
    application.include_router(evaluations_router, prefix="/api/v1")
    application.include_router(benchmarks_router, prefix="/api/v1")
    application.include_router(experiments_router, prefix="/api/v1")
    application.include_router(safety_router, prefix="/api/v1")
    application.include_router(dashboard_router, prefix="/api/v1")
    application.include_router(ablation_router, prefix="/api/v1")

    @application.get("/", tags=["system"])
    def home() -> dict[str, str]:
        return {
            "message": "Welcome to NEXUS LAB",
            "status": "running",
            "docs": "/docs",
        }

    @application.exception_handler(Exception)
    async def unhandled_exception(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logging.getLogger("nexus_lab").exception(
            "Unhandled server exception", extra={"path": str(request.url.path)}
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected server error occurred.",
                    "path": str(request.url.path),
                }
            },
        )

    return application


app = create_app()