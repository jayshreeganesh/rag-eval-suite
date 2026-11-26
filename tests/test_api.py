from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_dashboard_endpoints():
    health = client.get("/health")
    assert health.status_code == 200
    data = health.json()
    assert data["status"] == "healthy"
    assert data["pytest_sdk_available"] is True
    assert "faithfulness" in data["metrics_supported"]

    ui = client.get("/")
    assert ui.status_code == 200
    assert "RAG Evaluation Suite" in ui.text


def test_presets_and_single_evaluate_endpoint():
    presets_resp = client.get("/api/v1/presets")
    assert presets_resp.status_code == 200
    presets = presets_resp.json()
    assert len(presets) == 6

    eval_resp = client.post("/api/v1/evaluate", json={
        "case": presets[0],
        "use_llm_judge": False,
    })
    assert eval_resp.status_code == 200
    assert eval_resp.json()["passed"] is True


def test_preset_regression_suite_catches_failures_and_passes():
    resp = client.post("/api/v1/evaluate/preset-suite")
    assert resp.status_code == 200
    suite = resp.json()
    assert suite["total_cases"] == 6
    assert suite["passed_cases"] >= 1
    assert suite["failed_cases"] >= 3
    assert suite["overall_passed"] is False
    assert 0.0 <= suite["aggregate_metrics"]["faithfulness"] <= 1.0
