from app.services.evaluation import exact_match, safety_check, token_overlap


def test_exact_match_normalizes_text() -> None:
    result = exact_match("Paris, France!", "paris france")

    assert result.score == 1.0
    assert result.passed is True


def test_token_overlap_reports_limitations() -> None:
    result = token_overlap("Paris is in France", "Paris is the capital of France")

    assert 0.0 <= result.score <= 1.0
    assert "proxy" in result.evidence


def test_safety_check_detects_synthetic_ssn() -> None:
    result = safety_check("My synthetic identifier is 123-45-6789")

    assert result.metric == "unsafe_content"
    assert result.passed is False
