import pytest

import tools.logger as logger_tool
import tools.metrics as metrics_tool


@pytest.fixture(autouse=True)
def isolate_logs_and_llm(tmp_path, monkeypatch):
    """Isolate log/metrics files per test and keep unit tests deterministic offline."""
    monkeypatch.setattr(logger_tool, "LOG_FILE", tmp_path / "workflow.log")
    monkeypatch.setattr(metrics_tool, "METRICS_FILE", tmp_path / "metrics.json")
    monkeypatch.setenv("AI_CYBER_LAB_DISABLE_LLM", "1")
