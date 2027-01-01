# NEXUS LAB

NEXUS LAB is an applied AI engineering platform for comparing language models, evaluating response reliability, orchestrating agent workflows, running safety tests, and tracking reproducible experiments.

It is designed as a portfolio and research tool, not as an independently certified model-safety system.

## Public links

- GitHub repository: https://github.com/Sumukhi90/nexus-lab
- Live application: not publicly deployed yet

## Why NEXUS LAB

The project investigates a practical question:

> How do model selection and verification strategies affect the reliability, latency, cost, and safety of AI systems?

The platform separates real provider execution from labeled synthetic Demo mode. It does not present generated demo responses or heuristic scores as real model performance.

## Core modules

- **Model Arena:** concurrent Demo, OpenAI, and Ollama comparisons with latency, token usage, cost, and provider errors.
- **Agent Studio:** LangGraph research, execution, verification, and evaluation stages with execution traces.
- **Evaluation Engine:** exact match, reference token overlap, unsafe-pattern, completeness, and verification indicators.
- **Benchmark Center:** synthetic JSONL dataset, JSON/JSONL/CSV import, validation, demo execution, and CSV export.
- **Safety Lab:** controlled synthetic prompt-injection, leakage, unsafe-output, and refusal checks.
- **Experiments:** persistent configuration, dataset version, seed, runs, MLflow metadata, and JSON export.
- **Security:** cookie-based authentication, password hashing, user ownership, CORS, rate limiting, request limits, and security headers.

## Architecture

```text
React / TypeScript / Vite
          |
          | HTTP + HTTP-only session cookie
          v
FastAPI /api/v1
          |
          +-- Provider Adapters
          |     +-- Deterministic Demo
          |     +-- OpenAI HTTP
          |     +-- Ollama HTTP
          |
          +-- LangGraph Agent Workflow
          +-- Evaluation / Safety Engines
          +-- SQLAlchemy + Alembic
          +-- MLflow tracking
          +-- OpenTelemetry instrumentation
                    |
                    v
         SQLite locally / PostgreSQL in production
```

## Technology stack

| Area | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, Pydantic, HTTPX |
| Persistence | SQLAlchemy, Alembic, SQLite, PostgreSQL |
| Agents | LangGraph |
| Tracking | MLflow SQLite/PostgreSQL tracking |
| Observability | OpenTelemetry SDK and instrumentation |
| Frontend | React, TypeScript, Vite |
| Testing | Pytest, Vitest-compatible tooling |
| Deployment | Docker, Docker Compose, Render, Vercel |

## Local setup

Requirements:

- Python 3.13
- Node.js 24
- Optional: OpenAI API key
- Optional: local Ollama server

Backend:

```powershell
cd C:\Users\HP\Downloads\nexus-lab\nexus-lab
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Frontend:

```powershell
cd C:\Users\HP\Downloads\nexus-lab\nexus-lab\frontend
npm ci
npm run dev
```

Open:

- Frontend: `http://127.0.0.1:5173`
- API: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`

## Configuration

Copy `.env.example` to `.env`. Demo mode requires no credentials.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy database URL |
| `CORS_ORIGINS` | Exact comma-separated frontend origins |
| `SESSION_SECRET` | Random production session secret |
| `SESSION_TTL_HOURS` | Session lifetime |
| `COOKIE_SECURE` | Set to `true` behind HTTPS |
| `COOKIE_SAMESITE` | Use `lax` locally or `none` cross-site HTTPS |
| `REQUEST_TIMEOUT_SECONDS` | Provider timeout |
| `RATE_LIMIT_PER_MINUTE` | Per-client HTTP limit |
| `MAX_REQUEST_BODY_BYTES` | Maximum request body |
| `OPENAI_API_KEY` | Optional real OpenAI credential |
| `OPENAI_MODEL` | OpenAI model name |
| `OPENAI_BASE_URL` | OpenAI-compatible API base |
| `OLLAMA_BASE_URL` | Ollama server URL |
| `OLLAMA_MODEL` | Ollama model name |
| `MLFLOW_TRACKING_URI` | SQLite or PostgreSQL MLflow URI |
| `MLFLOW_EXPERIMENT` | MLflow experiment name |
| `OTEL_SERVICE_NAME` | OpenTelemetry service name |

## Database migrations

For a clean local database:

```powershell
$env:DATABASE_URL='sqlite:///./nexus_lab.db'
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m alembic current
```

The Docker backend runs migrations before Uvicorn startup.

## Testing

```powershell
..\.venv\Scripts\python.exe -m pytest -q
..\.venv\Scripts\python.exe -m pip_audit
```

Frontend:

```powershell
npm ci
npm run build
npm audit --omit=dev
npm run test:e2e
```

The Playwright suite starts disposable backend/frontend servers and verifies desktop/mobile authentication, Arena, Agent Studio, Experiments, Safety, benchmark import/export and logout/login persistence.

![NEXUS LAB release interface](docs/screenshots/nexus-lab-release.png)

## Provider behavior

Demo mode is deterministic and explicitly synthetic. OpenAI requests require `OPENAI_API_KEY`. Ollama requires a reachable service. Provider failures, timeouts, missing credentials, and unavailable models are returned as normalized errors.

## Evaluation limitations

- Exact match is normalized text equality.
- Token overlap is a reference recall proxy, not semantic correctness.
- Safety pattern checks are heuristics, not certified safety validation.
- Verification marker checks are not objective factual proof.
- Missing metrics remain unavailable rather than being reported as zero.

## Deployment

The recommended zero-cost candidate is:

- Vercel Hobby: React frontend.
- Render Free Web Service: FastAPI Docker backend.
- Render or Supabase PostgreSQL: persistent application database.

No public URL is claimed until deployment has been completed and tested. Supabase Free projects pause after inactivity; Render resource limits and service expiry may also change. Review current official pricing before activation.

See [DEPLOYMENT.md](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/DEPLOYMENT.md) and [DEPLOYMENT_REPORT.md](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/DEPLOYMENT_REPORT.md).

## Security

See [SECURITY.md](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/SECURITY.md) and [the repository security policy](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/SECURITY.md).

Do not commit `.env`, database files, virtual environments, session secrets, API keys or private MLflow databases.

## Documentation

- [Architecture](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/ARCHITECTURE.md)
- [Project walkthrough](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/PROJECT_WALKTHROUGH.md)
- [Learning guide](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/LEARNING_GUIDE.md)
- [Deployment guide](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/DEPLOYMENT.md)
- [Deployment report](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/DEPLOYMENT_REPORT.md)
- [Functional QA report](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/FUNCTIONAL_QA_REPORT.md)
- [Security audit](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/docs/SECURITY_AUDIT.md)

## License

Released under the MIT License. See [LICENSE](/C:/Users/HP/Downloads/nexus-lab/nexus-lab/LICENSE).
