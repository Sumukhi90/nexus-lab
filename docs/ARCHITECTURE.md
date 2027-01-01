# NEXUS LAB Architecture

## Runtime flow

```text
React/Vite
    |
    | HTTP/JSON
    v
FastAPI /api/v1
    |
    +-- Arena routes --> provider adapters --> Demo / OpenAI / Ollama
    +-- Agent routes --> LangGraph workflow --> trace and verification
    +-- Evaluation routes --> deterministic metrics
    +-- Safety routes --> controlled pattern tests
    +-- Benchmark routes --> JSON/JSONL/CSV imports and exports
    +-- Experiment routes --> SQLAlchemy persistence
```

## Persistence

SQLAlchemy models store experiments, experiment runs, agent executions, and safety results. SQLite is the default local database. PostgreSQL is the production Compose target. Alembic owns schema migrations.

## Provider boundary

Provider adapters accept a prompt and return a normalized response containing provider/model identity, latency, token fields, estimated cost, output, or a normalized error. The API layer does not perform provider-specific HTTP parsing.

## Agent workflow

LangGraph connects deterministic research, execution, verification, and evaluation nodes. Verification can be disabled without removing the execution node. Scores are workflow proxies, not evidence of objective truth.

## Experiment metadata

Experiments carry configuration snapshots, dataset versions, and optional random seeds. Arena results create experiment runs under an implicit saved-comparison experiment.

## Deployment

Docker Compose runs PostgreSQL, the FastAPI backend, and the Nginx-hosted frontend. A reverse proxy should terminate TLS and restrict CORS in production.
