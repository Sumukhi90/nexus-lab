# Deployment Report

## Status

Public deployment was not completed in this repository session because no public hosting account or provider project was authorized. Docker, Render, Supabase and Vercel configuration is prepared, but no live URL is claimed.

Repository: https://github.com/Sumukhi90/nexus-lab

Release verification:

- Backend: 24 pytest tests passed.
- Frontend: production build passed.
- Browser: 2 desktop/mobile Playwright journeys passed.
- Migration: clean SQLite migration reached 20270102_auth (head).
- Frontend audit: 0 vulnerabilities.
- Docker: unavailable and therefore not executed.
- Public deployment: not activated.

## Recommended architecture

```text
Vercel Static/Vite Frontend
  -> HTTPS REST requests
Render Docker Web Service
  -> Alembic migrations
  -> FastAPI
  -> PostgreSQL
Managed PostgreSQL (Render or Supabase)
  -> Application data
  -> MLflow SQLite/PostgreSQL tracking metadata
```

## Hosting pricing review

Checked official pricing pages:

- Vercel: Hobby hosting is `$0/mo`, but temporary URLs expire unless claimed; frontend hosting is suitable.
- Render: Hobby workspace and free web/database compute options are listed at `$0/mo`, with service and database resource limits. Production persistence and remaining free-service availability must be checked in the current dashboard.
- Supabase: Free PostgreSQL is `$0/mo` with 500 MB database, but free projects are paused after inactivity.

This is a zero-cost candidate architecture, not a guaranteed permanent free production SLA.

## Production constraints

- Set `VITE_API_URL` to the public Render API origin.
- Set `CORS_ORIGINS` to the exact Vercel origin.
- Set `COOKIE_SECURE=true`.
- Set `COOKIE_SAMESITE=none` for cross-origin frontend/API cookies.
- Set `DATABASE_URL` to managed PostgreSQL.
- Set `MLFLOW_TRACKING_URI` to a PostgreSQL MLflow-compatible URI.
- Generate a strong `SESSION_SECRET`.
- Do not use local SQLite or local MLflow file storage for persistent public deployment.
- Use provider-managed PostgreSQL backups.

## Docker

Docker is unavailable in this verification environment. The repository includes `Dockerfile`, `docker-compose.yml`, and migration startup behavior. These remain unverified until Docker is available.
