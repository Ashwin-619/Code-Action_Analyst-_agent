from app.verifier import verify_output_dict


def test_valid_grounded_dict():
    answer = {
        "summary": "Computed revenue total and average order value.",
        "metrics": {"total_revenue": 12345.67, "avg_order": 98.5},
        "assumptions": ["Null rows excluded"],
    }
    observations = "Total revenue: $12,345.67 | Mean order value = 98.50"
    assert verify_output_dict(answer, observations) == []


def test_hallucinated_metric_rejected():
    answer = {
        "summary": "Reported a fabricated metric.",
        "metrics": {"total_revenue": 9999.0},
        "assumptions": [],
    }
    observations = "Total revenue: 1,200.00"
    errors = verify_output_dict(answer, observations)
    assert any("total_revenue" in err for err in errors)


def test_nan_metric_rejected():
    answer = {
        "summary": "NaN metric value.",
        "metrics": {"ratio": float("nan")},
        "assumptions": [],
    }
    errors = verify_output_dict(answer, "ratio: 0.5")
    assert any("finite" in err for err in errors)


def test_missing_required_key_rejected():
    answer = {
        "summary": "Missing assumptions key.",
        "metrics": {"count": 10},
    }
    errors = verify_output_dict(answer, "count = 10")
    assert any("assumptions" in err for err in errors)
