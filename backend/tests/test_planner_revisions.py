from agents.planner import plan_response
from agents.verifier import verify


sample_analysis = {
    "incident_type": "Brute Force Attack",
    "severity": "High"
}

sample_research = {
    "mitre_technique": "T1110"
}


def test_initial_plan_missing_recovery():

    plan = plan_response(
        sample_analysis,
        sample_research,
        0,
        None
    )

    result = verify(plan)

    assert result["approved"] is False
    assert "Recovery" in result["reason"]


def test_revised_plan_passes_verification():

    plan = plan_response(
        sample_analysis,
        sample_research,
        1,
        "Recovery procedure missing."
    )

    result = verify(plan)

    assert result["approved"] is True


def test_revised_plan_contains_restore_step():

    plan = plan_response(
        sample_analysis,
        sample_research,
        1,
        "Recovery procedure missing."
    )

    actions = plan["actions"]

    assert any(
        "restore" in action.lower()
        for action in actions
    )


def test_revised_plan_contains_report_step():

    plan = plan_response(
        sample_analysis,
        sample_research,
        1,
        "Recovery procedure missing."
    )

    actions = plan["actions"]

    assert any(
        "report" in action.lower()
        for action in actions
    )


def test_iteration_is_incremented():

    plan = plan_response(
        sample_analysis,
        sample_research,
        1,
        "Recovery procedure missing."
    )

    assert plan["iteration"] == 2