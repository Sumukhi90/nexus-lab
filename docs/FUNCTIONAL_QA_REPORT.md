# Functional QA Report

## Executed release gates

- Backend pytest suite: 24 tests passed.
- Frontend production build: passed.
- Playwright desktop/mobile suite: 2 tests passed.
- Frontend dependency audit: 0 vulnerabilities.
- Python dependency audit: Pillow 13.0.0 CVE-2026-137940 remains externally unresolved.
- Clean Alembic migration: 20270102_auth (head).

## Desktop browser journey

Verified in Chromium:

- Homepage and Model Arena load.
- Registration creates a persistent authenticated session.
- Demo Arena executes a labeled synthetic response.
- Arena comparison is saved.
- LangGraph Agent Studio executes and displays four nodes.
- Experiments can be created and listed.
- Safety Lab executes and displays synthetic test evidence.
- Benchmark JSON import validates and reports imported case count.
- Demo benchmark execution runs.
- CSV export produces a browser download.
- Logout invalidates the browser session.
- Login restores the account.
- Reload restores the authenticated user.

Screenshot: [NEXUS LAB release screenshot](./screenshots/nexus-lab-release.png)

## Mobile browser journey

Verified at 390 x 844:

- Model Arena layout loads.
- Authentication modal opens and remains scrollable.

## Backend capabilities

Passed:

- Authentication registration, login, logout and `/auth/me`.
- Protected experiment, agent, save, benchmark import, safety and dashboard mutations.
- Cross-origin mutation rejection.
- User-owned dashboard and safety-history filtering.
- Invalid benchmark JSON rejection.
- Security headers.
- Provider timeout normalization.
- Demo provider execution.
- Agent with and without verification.

Requires external credentials or infrastructure:

- Live OpenAI inference.
- Live Ollama inference beyond local service discovery.
- Public HTTPS cross-site cookie verification.
- PostgreSQL restart/persistence testing.
- Public Docker Compose startup.
- Public deployment.

## Known UI behavior

- Ollama availability is discovered through `/api/tags`.
- OpenAI is disabled until `OPENAI_API_KEY` is configured.
- Demo cost is labeled synthetic rather than a real paid-provider estimate.
