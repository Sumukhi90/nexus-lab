# Deployment

## Recommended architecture

Use **Render** as the recommended initial deployment because it supports a Docker web service, managed PostgreSQL, HTTPS, health checks, environment variables, and persistent deployment configuration with modest operational complexity.

```text
Browser
  -> Static frontend (Render Static Site or CDN)
  -> HTTPS REST API (Render Web Service)
  -> Managed PostgreSQL
  -> Optional MLflow tracking URI
  -> Optional OpenAI / Ollama services
```

## Pre-deployment checks

```powershell
cd C:\Users\HP\Downloads\nexus-lab\nexus-lab
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe -m pip_audit
..\.venv\Scripts\python.exe -m alembic upgrade head

cd frontend
npm run build
npm audit --omit=dev
```

Docker is not available in the current environment. A Docker host may validate with:

```powershell
docker compose up --build
docker compose ps
docker compose exec backend python -m alembic current
```

## Backend environment variables

- `DATABASE_URL`: managed PostgreSQL URL.
- `CORS_ORIGINS`: exact HTTPS frontend origins.
- `SESSION_SECRET`: cryptographically random 32-byte value.
- `SESSION_TTL_HOURS`: normally 12.
- `COOKIE_SECURE=true` in HTTPS production.
- `REQUEST_TIMEOUT_SECONDS`: provider timeout.
- `RATE_LIMIT_PER_MINUTE`: sensitive endpoint limit.
- `MAX_REQUEST_BODY_BYTES`: request body limit.
- `OPENAI_API_KEY`: optional real OpenAI credential.
- `OPENAI_MODEL`, `OPENAI_BASE_URL`: provider configuration.
- `OLLAMA_BASE_URL`, `OLLAMA_MODEL`: optional local or reachable Ollama.
- `MLFLOW_TRACKING_URI`: optional local file or remote tracking server.
- `MLFLOW_EXPERIMENT`: experiment name.
- `OTEL_SERVICE_NAME`: tracing service name.

Never set production values in `.env.example`.

## Database migrations

Set `DATABASE_URL` before migration, then:

```powershell
python -m alembic upgrade head
python -m alembic current
```

The Docker backend command runs migrations before Uvicorn. For a managed database, rotate credentials and run migrations as a separate deploy step or release command where possible.

## PostgreSQL backup

Use provider-managed automatic backups and point-in-time recovery. Before a release:

1. Confirm the latest backup.
2. Create a manual snapshot.
3. Run migrations.
4. Run health and smoke checks.

Recovery: provision a new PostgreSQL service, restore the snapshot, set `DATABASE_URL`, run `alembic upgrade head`, and validate authentication and experiment history.

## Frontend build

Set `VITE_API_URL` to the public HTTPS backend origin:

```powershell
$env:VITE_API_URL="https://nexus-api.example.com"
npm run build
```
