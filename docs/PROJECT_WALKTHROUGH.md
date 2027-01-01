# NEXUS LAB Project Walkthrough

## System overview

```text
Browser
  -> React/Vite UI
  -> FastAPI /api/v1
     -> Pydantic validation
     -> Service/provider/workflow logic
     -> SQLAlchemy
        -> SQLite locally / PostgreSQL in Docker
```

## A request end to end

For a Model Arena request, the browser sends a JSON body to `POST /api/v1/arena/compare`. Pydantic validates the prompt length and provider identifiers in [arena.py](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/app/schemas/arena.py). The route in [arena.py](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/app/api/routes/arena.py) concurrently calls provider adapters.

An adapter returns `NormalizedResponse`: provider, model, output, latency, tokens, cost, or a normalized error. Demo mode creates a clearly marked synthetic answer. OpenAI and Ollama adapters make real HTTP calls only when selected and configured.

## Provider behavior

OpenAI requires `OPENAI_API_KEY`. Ollama requires a reachable Ollama server. Provider availability is checked before provider cards are enabled. Unconfigured or unavailable providers do not silently become successful responses.

## Agent workflow

The LangGraph workflow is in [agents.py](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/app/services/agents.py). It has four nodes:

1. Research structures the prompt and constraints.
2. Execution creates the demo response.
3. Verification checks explicit unsupported-claim markers, or is skipped.
4. Evaluation records transparent completeness, instruction-following, and verification proxies.

The trace and metrics are returned by the API and stored in `agent_executions`.

## Evaluation limitations

Exact-match is deterministic but strict. Token overlap is a reference recall proxy, not semantic correctness. Safety patterns are controlled heuristics, not proof of general safety. Unavailable metrics remain `null` instead of being fabricated as zero.

## Persistence

[models.py](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/app/db/models.py) defines experiments, experiment runs, agent executions, and safety results. SQLAlchemy manages sessions. Alembic migrations create the production schema. SQLite is the default local database; Docker Compose provides PostgreSQL.

## Authentication

Registration and login use PBKDF2-SHA256 password hashing and opaque HTTP-only session cookies. The server stores only a SHA-256 session-token hash, expiry, and user relationship. Experiment, agent, save, benchmark-import, ablation, and export mutations require the authenticated user. Resource queries filter by `owner_id`.

## Experiments and ablations

Experiments store configuration, dataset version, seed, and runs. The verification ablation endpoint runs a Demo-only controlled comparison with verification enabled and disabled. It does not claim statistical significance.

When configured, experiment creation and saved Arena runs call the MLflow tracking integration in [mlflow_tracking.py](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/app/services/mlflow_tracking.py). The default URI is local `./mlruns`. A real provider or remote MLflow server can be selected through environment variables. MLflow failures are reported without blocking the database operation.

OpenTelemetry initializes a FastAPI resource and HTTPX instrumentation. Traces are local SDK spans unless an exporter/collector is added by deployment configuration.

## Frontend

React sends API requests and renders loading, empty, success, and error states. `VITE_API_URL` can point the build at a backend origin. Provider cards disable unavailable providers. The UI has no hidden demo data presented as real model measurements.

## Deployment

The backend Docker image runs Uvicorn. The frontend Docker image builds Vite and serves static files through Nginx. PostgreSQL persists data to a named volume. Configure secrets with `.env`; never commit real credentials.

Recommended local flow:

```powershell
cd C:\Users\HP\Downloads\nexus-lab\nexus-lab
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
cd frontend
npm run dev
```
