# Security Policy

## Supported use

NEXUS LAB is a portfolio and research application. It is not a certified safety system.

## Reporting a vulnerability

Do not publish secrets or vulnerable details in a public issue. Open a private security report through GitHub Security Advisories or contact the repository maintainer through GitHub.

Include:

- affected component and version
- reproduction steps
- impact assessment
- suggested remediation if available

## Secret handling

Never commit `.env`, API keys, provider tokens, database passwords or private session material. Provider credentials and session secrets must be supplied through environment variables.

## Security controls

- HTTP-only, Secure, SameSite cookies in production
- PBKDF2-SHA256 password hashing
- Session tokens stored only as SHA-256 hashes
- Resource ownership checks
- CORS allowlists
- Request-size limits
- In-memory rate limiting
- Security headers
- Generic unhandled-error responses

The current in-memory rate limiter should be replaced by Redis or edge middleware before a horizontally scaled deployment.
