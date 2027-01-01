# Security

## Authentication

NEXUS LAB uses HTTP-only, SameSite=Lax session cookies backed by server-side session records. Passwords are salted and hashed with PBKDF2-SHA256 using 210,000 iterations.

Production sessions require:

- `SESSION_SECRET` set to a cryptographically random value.
- `COOKIE_SECURE=true`.
- HTTPS for frontend and API origins.
- A database with durable session storage.

Cookie tokens are stored only as SHA-256 hashes. Plain session tokens are never written to the database.

## Authorization

Experiments, agent executions, Arena saves, benchmark imports, ablation runs, and experiment exports require authentication. Resources carry `owner_id`, and list/export operations filter by the authenticated owner.

## Secrets

Provider credentials remain in environment variables. Frontend code and API responses do not expose provider keys or session secrets. Secrets must not be committed.

## Network controls

- CORS origins are deployment-configurable.
- Expensive endpoints are subject to an in-memory per-client rate limit.
- Request bodies are limited by `MAX_REQUEST_BODY_BYTES`.
- Security headers include `X-Content-Type-Options`, `X-Frame-Options`, and restrictive referrer/permissions policies.

For multiple application instances, replace the in-memory rate limiter with Redis or a managed edge rate limiter.

## Error handling

Unhandled exceptions are logged with request path context and return a generic JSON error. Provider failures are normalized and do not expose upstream response bodies or credentials.

## Dependency review

Run:

```powershell
python -m pip_audit
npm audit --omit=dev
```

As of the final verification, `pip-audit` reports one Pillow 13.0.0 vulnerability (`CVE-2026-137940`) with no published fix. It is recorded as an externally blocked residual because no compatible patched release is available. CI ignores only this exact advisory; other actionable findings fail the pipeline.
