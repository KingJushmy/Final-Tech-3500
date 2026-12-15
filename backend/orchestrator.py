from agents.analyzer import analyze
from agents.researcher import research
from agents.planner import plan_response
from agents.verifier import verify

from tools.logger import save_log
from tools.metrics import update_metrics

MAX_ITERATIONS = 3


def run_workflow(incident):

    # Validate input
    if not incident.strip():

        result = {
            "success": False,
            "error": "Incident description required."
        }

        return result

    workflow_log = []

    # -------------------------
    # Agent 1: Analyzer
    # -------------------------
    analysis = analyze(incident)

    workflow_log.append({
        "agent": "Analyzer",
        "output": analysis
    })

    if analysis.get("incident_type") == "Invalid Input":
        result = {
            "success": False,
            "error": "Unrecognized or invalid cybersecurity incident description.",
            "iterations": 0,
            "analysis": analysis,
            "workflow": workflow_log,
        }
        update_metrics(success=False, iterations=0)
        save_log(result)
        return result

    # -------------------------
    # Agent 2: Researcher
    # -------------------------
    research_data = research(analysis, incident)

    workflow_log.append({
        "agent": "Researcher",
        "handoff_from": "Analyzer",
        "output": research_data
    })

    iteration = 0
    feedback = None

    # -------------------------
    # Revision Loop
    # -------------------------
    while iteration < MAX_ITERATIONS:

        # Agent 3: Planner

        plan = plan_response(
            analysis,
            research_data,
            iteration,
            feedback
        )

        workflow_log.append({
            "agent": "Planner",
            "handoff_from": "Verifier" if feedback else "Researcher",
            "iteration": iteration + 1,
            "feedback_received": feedback,
            "output": plan
        })

        # Agent 4: Verifier

        verification = verify(plan)

        workflow_log.append({
            "agent": "Verifier",
            "handoff_from": "Planner",
            "iteration": iteration + 1,
            "output": verification
        })

        # Success Condition

        if verification["approved"]:

            result = {
                "success": True,
                "iterations": iteration + 1,
                "analysis": analysis,
                "research": research_data,
                "plan": plan,
                "verification": verification,
                "workflow": workflow_log
            }

            update_metrics(
                success=True,
                iterations=iteration + 1
            )

            save_log(result)

            return result

        # Revision Required

        feedback = verification["reason"]

        workflow_log.append({
            "agent": "Revision Loop",
            "iteration": iteration + 1,
            "message":
            f"Verifier rejected plan. Feedback: {feedback}"
        })

        iteration += 1

    # -------------------------
    # Stopping Rule Triggered
    # -------------------------

    result = {
        "success": False,
        "message":
        "Maximum iterations reached without approval.",
        "iterations": MAX_ITERATIONS,
        "analysis": analysis,
        "research": research_data,
        "workflow": workflow_log
    }

    update_metrics(
        success=False,
        iterations=MAX_ITERATIONS
    )

    save_log(result)

    return result