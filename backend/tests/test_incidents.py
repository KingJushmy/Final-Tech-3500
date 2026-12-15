from orchestrator import run_workflow


def test_phishing():
    result = run_workflow(
        "Suspicious phishing email"
    )

    assert result["success"] is True


def test_ransomware():
    result = run_workflow(
        "Ransomware encrypted company files"
    )

    assert result["success"] is True


def test_sql_injection():
    result = run_workflow(
        "SQL injection detected"
    )

    assert result["success"] is True