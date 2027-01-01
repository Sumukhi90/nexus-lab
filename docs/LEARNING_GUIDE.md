# NEXUS LAB Learning Guide

## The purpose

NEXUS LAB is a hands-on platform for comparing AI systems under visible conditions. It helps answer how provider choice and verification affect response quality, latency, cost, and safety.

## How the technologies fit

- **Python**: implements models, metrics, adapters, persistence, and API logic.
- **FastAPI**: provides validated HTTP APIs and interactive OpenAPI documentation.
- **Pydantic**: validates request and response structures.
- **SQLAlchemy**: maps Python classes to database tables.
- **Alembic**: applies versioned schema changes.
- **SQLite**: needs no server and is suitable for local development.
- **PostgreSQL**: supports production persistence.
- **LangGraph**: expresses an explicit stateful agent workflow.
- **HTTPX**: makes provider API calls asynchronously.
- **React/TypeScript**: builds the interactive dashboard.
- **Vite**: provides fast local development and a production frontend build.

## Communication flow

The browser calls `http://localhost:8000/api/v1/...`. FastAPI validates the request, calls a service or provider adapter, and returns JSON. Provider credentials stay in server environment variables. The browser never receives secrets.

## Provider adapters

An adapter translates provider-specific details into `NormalizedResponse`. This allows the arena route to run Demo, OpenAI, and Ollama results through one common function. Demo mode deliberately generates a synthetic response and labels it.

## Agent workflow

LangGraph uses one shared state dictionary:

1. Research structures the task.
2. Execution creates an answer.
3. Verification applies deterministic unsupported-claim indicators.
4. Evaluation records transparent proxies.

Verification can be disabled. The absence of verification is recorded in the execution trace.

## Evaluation

Exact-match normalizes alphanumeric text. Token overlap measures reference recall and is not semantic correctness. Safety patterns are controlled indicators, not a general safety classifier.

## Persistence

The database stores experiments, runs, workflows, and safety reports. `init_db` creates local tables during development; Alembic migrations are the explicit production schema mechanism.

## Deployment

Docker Compose starts PostgreSQL, FastAPI, and an Nginx frontend. Environment variables configure providers and database credentials. Docker is not required for local SQLite development.
