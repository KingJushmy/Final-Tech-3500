from fastapi.testclient import TestClient

import agents.analyzer as analyzer_agent
import agents.planner as planner_agent
import agents.verifier as verifier_agent
import orchestrator
from main import app
from tools.ioc_extractor import extract_iocs


def test_api_analyze_and_metrics_endpoints():
    client = TestClient(app)

    home_resp = client.get("/")
    assert home_resp.status_code == 200
    assert home_resp.json()["status"] == "running"

    analyze_resp = client.post(
        "/analyze",
        json={"incident": "Ransomware encrypted company files"},
    )
    assert analyze_resp.status_code == 200
    body = analyze_resp.json()
    assert body is not None
    assert body["success"] is True
    assert body["analysis"]["incident_type"] == "Ransomware"
    assert body["plan"]["mitre_technique"] == "T1486"
    assert body["verification"]["approved"] is True

    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    metrics = metrics_resp.json()
    assert metrics["total_runs"] == 1
    assert metrics["successful_runs"] == 1
    assert metrics["failed_runs"] == 0


def test_llm_path_and_invalid_input_handling(monkeypatch):
    monkeypatch.setenv("AI_CYBER_LAB_DISABLE_LLM", "0")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    monkeypatch.setattr(
        analyzer_agent,
        "call_json_llm",
        lambda *_args, **_kwargs: {
            "incident_type": "Invalid Input",
            "severity": "Low",
            "confidence": 0.95,
            "summary": "Input does not describe a security event.",
        },
    )

    client = TestClient(app)
    resp = client.post("/analyze", json={"incident": "asdfghjkl qwerty zxcvbn"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is False
    assert "invalid" in data["error"].lower()

    metrics = client.get("/metrics").json()
    assert metrics["failed_runs"] == 1


def test_llm_failure_triggers_fallback_safely(monkeypatch):
    monkeypatch.setenv("AI_CYBER_LAB_DISABLE_LLM", "0")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    monkeypatch.setattr(analyzer_agent, "call_json_llm", lambda *_a, **_k: None)
    monkeypatch.setattr(planner_agent, "call_json_llm", lambda *_a, **_k: None)
    monkeypatch.setattr(verifier_agent, "call_json_llm", lambda *_a, **_k: None)

    analysis = analyzer_agent.analyze("SQL injection detected")
    assert analysis["incident_type"] == "SQL Injection"
    assert analysis["fallback"]["status"] == "fallback"

    plan = planner_agent.plan_response(
        analysis,
        {"tool_output": "T1190"},
        iteration=0,
        feedback=None,
    )
    assert plan["mitre_technique"] == "T1190"
    assert plan["fallback"]["status"] == "fallback"

    verification = verifier_agent.verify(plan)
    assert verification["approved"] is False
    assert verification["fallback"]["status"] == "fallback"


def test_ioc_extractor_and_planner_integration():
    incident = (
        "Phishing email from attacker@evil-domain.com linking to "
        "https://evil-domain.com/login from IP 192.168.10.55"
    )
    iocs = extract_iocs(incident)
    assert iocs["ip_addresses"] == ["192.168.10.55"]
    assert iocs["emails"] == ["attacker@evil-domain.com"]
    assert "https://evil-domain.com/login" in iocs["urls"]
    assert iocs["total_iocs"] >= 3

    client = TestClient(app)
    resp = client.post("/analyze", json={"incident": incident})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert "IOC Extractor" in body["research"]["tools_used"]
    assert body["research"]["iocs"]["ip_addresses"] == ["192.168.10.55"]
    assert any("192.168.10.55" in action for action in body["plan"]["actions"])


def test_deterministic_invalid_input_guard():
    client = TestClient(app)
    for bad_input in ["asdfghjkl qwerty zxcvbn", "123456 !@#$%"]:
        resp = client.post("/analyze", json={"incident": bad_input})
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is False
        assert body["analysis"]["incident_type"] == "Invalid Input"


def test_loop_termination_max_iterations(monkeypatch):
    monkeypatch.setattr(
        orchestrator,
        "verify",
        lambda _plan: {
            "approved": False,
            "reason": "Manual CISO approval required.",
        },
    )

    client = TestClient(app)
    resp = client.post("/analyze", json={"incident": "DDoS attack on public gateway"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is False
    assert body["iterations"] == orchestrator.MAX_ITERATIONS
    assert body["message"] == "Maximum iterations reached without approval."
