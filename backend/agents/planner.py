from tools.fallback import recovery_message
from tools.llm import call_json_llm, is_llm_enabled


def _deterministic_actions(feedback, iocs=None):
    actions = [
        "Review security logs",
        "Block suspicious IP addresses",
        "Enable MFA",
    ]

    if iocs and iocs.get("total_iocs", 0) > 0:
        indicators = (
            iocs.get("ip_addresses", [])
            + iocs.get("domains", [])
            + iocs.get("urls", [])
            + iocs.get("hashes", [])
        )
        if indicators:
            actions.append(
                f"Block/quarantine extracted IOCs: {', '.join(indicators[:5])}"
            )

    if feedback:
        lower_feedback = feedback.lower()

        if "recovery" in lower_feedback or "restore" in lower_feedback:
            actions.append("Restore affected services")
            actions.append("Create recovery report")

        if "documentation" in lower_feedback or "document" in lower_feedback:
            actions.append("Document findings")

        if "monitor" in lower_feedback:
            actions.append("Increase system monitoring")

    return actions


def plan_response(analysis, research, iteration, feedback=None):
    mitre_technique = research.get("mitre_technique") or research.get(
        "tool_output", "Unknown Technique"
    )
    iocs = research.get("iocs", {})
    llm_used = is_llm_enabled()

    actions = None
    if llm_used:
        llm_result = call_json_llm(
            system_prompt=(
                "You are a cybersecurity incident response planner. Return JSON with a single key "
                "'actions': a list of 4 to 6 concise, concrete response steps tailored to the incident. "
                "If IOCs are provided, reference blocking/containing them. "
                "If verifier feedback is provided, make sure the revised plan explicitly addresses it "
                "(for example, including restoration/recovery steps, monitoring, and documentation)."
            ),
            user_prompt=(
                f"Incident Type: {analysis['incident_type']}\n"
                f"Severity: {analysis['severity']}\n"
                f"MITRE Technique: {mitre_technique}\n"
                f"Extracted IOCs: {iocs}\n"
                f"Iteration: {iteration + 1}\n"
                f"Verifier Feedback: {feedback or 'None'}"
            ),
        )
        raw_actions = llm_result.get("actions") if llm_result else None
        if (
            isinstance(raw_actions, list)
            and raw_actions
            and all(isinstance(item, str) and item.strip() for item in raw_actions)
        ):
            actions = [item.strip() for item in raw_actions]

    used_fallback = False
    if actions is None:
        actions = _deterministic_actions(feedback, iocs)
        if llm_used:
            used_fallback = True

    plan = {
        "incident_type": analysis["incident_type"],
        "severity": analysis["severity"],
        "mitre_technique": mitre_technique,
        "iteration": iteration + 1,
        "actions": actions,
    }

    if used_fallback:
        plan["fallback"] = recovery_message()

    return plan
