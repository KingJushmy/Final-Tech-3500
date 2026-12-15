from tools.fallback import recovery_message
from tools.ioc_extractor import extract_iocs
from tools.llm import call_json_llm
from tools.mitre_lookup import lookup


def research(analysis, incident=""):
    incident_type = analysis["incident_type"]
    technique = lookup(incident_type)
    iocs = extract_iocs(incident)
    recommendation = "Gather related logs and evidence."
    used_fallback = False

    if technique == "Unknown Technique":
        used_fallback = True
        llm_result = call_json_llm(
            system_prompt=(
                "You are a threat intelligence researcher. Given a cybersecurity incident type, "
                "return JSON with 'mitre_technique' (MITRE ATT&CK ID like T1078 or Unknown Technique) "
                "and 'recommendation' (concise 1-sentence investigation recommendation)."
            ),
            user_prompt=f"Incident type: {incident_type}\nSeverity: {analysis.get('severity', 'Unknown')}",
        )
        if llm_result and isinstance(llm_result.get("mitre_technique"), str):
            technique = llm_result["mitre_technique"].strip() or technique
            if isinstance(llm_result.get("recommendation"), str) and llm_result["recommendation"].strip():
                recommendation = llm_result["recommendation"].strip()
            used_fallback = False

    output = {
        "tool_used": "MITRE Lookup",
        "tools_used": ["MITRE Lookup", "IOC Extractor"],
        "tool_input": incident_type,
        "tool_output": technique,
        "mitre_technique": technique,
        "iocs": iocs,
        "recommendation": recommendation,
    }

    if used_fallback:
        output["fallback"] = recovery_message()

    return output
