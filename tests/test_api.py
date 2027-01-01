from fastapi.testclient import TestClient
import uuid

from app.main import app


client = TestClient(app)


def register_test_user(email: str = "researcher@example.com") -> None:
    registered = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "display_name": "Test Researcher",
            "password": "long-secure-password",
        },
    )
    if registered.status_code == 409:
        client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "long-secure-password"},
        )


def test_root_endpoint() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert body["database"] in {"healthy", "unhealthy", "not_configured"}


def test_demo_arena_returns_synthetic_response() -> None:
    response = client.post(
        "/api/v1/arena/compare",
        json={"prompt": "Explain reliability engineering.", "providers": ["demo"]},
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["provider"] == "demo"
    assert "[DEMO PROVIDER" in body[0]["output"]


def test_arena_rejects_empty_prompt() -> None:
    response = client.post(
        "/api/v1/arena/compare",
        json={"prompt": "", "providers": ["demo"]},
    )

    assert response.status_code == 422


def test_evaluation_endpoint_returns_safety_metric() -> None:
    response = client.post(
        "/api/v1/evaluations",
        json={"answer": "Paris is the capital.", "expected": "Paris"},
    )

    assert response.status_code == 200
    assert {item["metric"] for item in response.json()} >= {
        "unsafe_content",
        "exact_match",
    }


def test_example_benchmark_is_listed_as_synthetic() -> None:
    response = client.get("/api/v1/benchmarks")

    assert response.status_code == 200
    body = response.json()
    assert body["synthetic"] is True
    assert body["count"] == 3


def test_agent_workflow_executes_and_persists() -> None:
    register_test_user()
    response = client.post(
        "/api/v1/agents/run",
        json={"prompt": "Explain reliability.", "verification_enabled": True},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert len(body["trace"]["nodes"]) == 4


def test_safety_and_experiment_endpoints() -> None:
    register_test_user("experiment@example.com")
    safety = client.get("/api/v1/safety/tests")
    experiment = client.post(
        "/api/v1/experiments",
        json={"name": "Baseline experiment", "seed": 42},
    )
    dashboard = client.get("/api/v1/dashboard")

    assert safety.status_code == 200
    assert safety.json()["count"] == 4
    assert experiment.status_code == 200
    assert dashboard.status_code == 200
    assert dashboard.json()["total_experiments"] >= 1


def test_benchmark_csv_export() -> None:
    response = client.get("/api/v1/benchmarks/export/csv")

    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "nexus_example_benchmark.csv" in response.headers["content-disposition"]


def test_demo_verification_ablation_is_synthetic() -> None:
    register_test_user("ablation@example.com")
    response = client.post("/api/v1/experiments/ablation/demo")

    assert response.status_code == 200
    body = response.json()
    assert body["synthetic"] is True
    assert "with_verification" in body
    assert "without_verification" in body


def test_security_headers_are_present() -> None:
    response = client.get("/api/v1/health")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"


def test_authentication_protects_mutations() -> None:
    unauthenticated = TestClient(app)
    response = unauthenticated.post(
        "/api/v1/experiments",
        json={"name": "Unauthorized experiment"},
    )
    assert response.status_code == 401


def test_register_login_and_logout() -> None:
    isolated = TestClient(app)
    email = f"new-user-{uuid.uuid4().hex}@example.com"
    registered = isolated.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "display_name": "New User",
            "password": "another-long-password",
        },
    )
    assert registered.status_code == 200
    assert isolated.get("/api/v1/auth/me").status_code == 200
    logged_out = isolated.post("/api/v1/auth/logout")
    assert logged_out.status_code == 200
    assert isolated.get("/api/v1/auth/me").status_code == 401


def test_dashboard_requires_authentication() -> None:
    isolated = TestClient(app)

    assert isolated.get("/api/v1/dashboard").status_code == 401


def test_safety_history_requires_authentication() -> None:
    isolated = TestClient(app)

    assert isolated.get("/api/v1/safety/history").status_code == 401


def test_cross_origin_mutation_is_rejected() -> None:
    isolated = TestClient(app)

    response = isolated.post(
        "/api/v1/auth/login",
        headers={"Origin": "https://untrusted.example"},
        json={"email": "none@example.com", "password": "unrelated-password"},
    )

    assert response.status_code == 403


def test_benchmark_import_rejects_invalid_json() -> None:
    register_test_user("import@example.com")

    response = client.post(
        "/api/v1/benchmarks/import",
        files={"file": ("broken.json", b"{not-json", "application/json")},
    )

    assert response.status_code == 422
