from tools.fallback import recovery_message
from tools.llm import call_json_llm, is_llm_enabled


def _deterministic_verify(plan):
    actions = plan["actions"]
    has_recovery = any("restore" in action.lower() for action in actions)

    if not has_recovery:
        return {
            "approved": False,
            "reason": "Recovery procedure missing.",
        }

    return {
        "approved": True,
        "reason": "Plan verified successfully.",
    }


def verify(plan):
    llm_used = is_llm_enabled()
    if llm_used:
        llm_result = call_json_llm(
            system_prompt=(
                "You are a strict cybersecurity incident response verifier. Evaluate the proposed plan "
                "and return JSON with 'approved' (boolean) and 'reason' (short 1-sentence explanation). "
                "A plan must include containment, recovery/restoration procedures, monitoring, and documentation "
                "to be approved. If any critical category is missing, set approved=false and state what is missing."
            ),
            user_prompt=(
                f"Incident Type: {plan.get('incident_type')}\n"
                f"Severity: {plan.get('severity')}\n"
                f"MITRE Technique: {plan.get('mitre_technique')}\n"
                f"Actions: {plan.get('actions')}"
            ),
        )
        if (
            llm_result
            and isinstance(llm_result.get("approved"), bool)
            and isinstance(llm_result.get("reason"), str)
            and llm_result["reason"].strip()
        ):
            return {
                "approved": llm_result["approved"],
                "reason": llm_result["reason"].strip(),
            }

    result = _deterministic_verify(plan)
    if llm_used:
        result["fallback"] = recovery_message()
    return result
