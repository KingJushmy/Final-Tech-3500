from orchestrator import run_workflow


def test_revision_loop_completes():

    result = run_workflow(
        "Repeated failed login attempts from multiple IP addresses"
    )

    assert result["success"] is True

    assert result["iterations"] == 2

    assert (
        result["verification"]["approved"]
        is True
    )