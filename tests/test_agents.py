from app.services.agents import run_agent_workflow


def test_agent_workflow_with_verification() -> None:
    result = run_agent_workflow("Explain reliability.", verification_enabled=True)

    assert result["output"]
    assert result["verification"]["passed"] is True
    assert [node["node"] for node in result["trace"]] == [
        "research",
        "execution",
        "verification",
        "evaluation",
    ]


def test_agent_workflow_can_skip_verification() -> None:
    result = run_agent_workflow("Explain reliability.", verification_enabled=False)

    assert result["verification"]["enabled"] is False
    assert result["trace"][2]["status"] == "skipped"
