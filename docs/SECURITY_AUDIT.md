# Security Audit

## Implemented controls

- PBKDF2-SHA256 password hashing with an independent random salt.
- 210,000 PBKDF2 iterations.
- HTTP-only session cookies.
- Session tokens stored only as SHA-256 hashes.
- Configurable Secure and SameSite cookie settings.
- Server-side session expiry.
- Logout session deletion.
- Authentication required for sensitive mutations and exports.
- Resource ownership filtering for experiments, agent runs, safety records and dashboard data.
- CORS allowlisting.
- Origin rejection for unsafe cross-origin mutations.
- Request body limits.
- Per-client in-memory rate limiting.
- Security headers.
- Generic unhandled-exception responses.
- Provider keys remain server/environment based.

## Cross-user isolation

Backend tests verify protected experiment creation and dashboard/authentication behavior. Dashboard, experiments, agent history, safety history and experiment export filter by owner.

The in-memory rate limiter is process-local and must be replaced with Redis or edge middleware for horizontal scaling.

## Dependency findings

- Frontend npm audit: 0 vulnerabilities.
- Python audit: `Pillow 13.0.0` reports `CVE-2026-137940`.
- No compatible patched Pillow release was available at verification time.

The application does not use Pillow directly. The finding is retained rather than silently suppressed and is blocked as externally unresolved.

## Secret scan

No GitHub tokens, private keys, provider keys or database passwords were found in tracked source. `.env`, SQLite databases, MLflow databases and virtual environments are ignored.

## Remaining production risks

- HTTPS cookie behavior must be verified on the final public origins.
- CSRF protection is supplemented by origin validation and SameSite policy; a dedicated double-submit or framework CSRF token is still recommended for a larger public deployment.
- The current rate limiter is not distributed.
- Password reset and account recovery are not implemented.
- Public deployment was not activated.
