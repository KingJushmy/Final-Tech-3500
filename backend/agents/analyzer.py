import re

from tools.fallback import recovery_message
from tools.llm import call_json_llm, is_llm_enabled

KEYBOARD_MASH_TOKENS = {
    "qwerty",
    "asdf",
    "asdfg",
    "asdfgh",
    "asdfghjkl",
    "zxcv",
    "zxcvb",
    "zxcvbn",
    "zxcvbnm",
    "qazwsx",
}
CONSONANT_CLUSTER_RE = re.compile(r"[bcdfghjklmnpqrstvwxyz]{5,}")


def _looks_like_gibberish(incident: str) -> bool:
    stripped = incident.strip()
    if len(stripped) < 4 or not any(ch.isalpha() for ch in stripped):
        return True

    tokens = re.findall(r"[a-zA-Z]+", stripped.lower())
    if not tokens or all(len(t) < 2 for t in tokens):
        return True

    mash_count = 0
    for token in tokens:
        has_vowel = any(ch in "aeiouy" for ch in token)
        if (
            token in KEYBOARD_MASH_TOKENS
            or CONSONANT_CLUSTER_RE.search(token)
            or (len(token) >= 4 and not has_vowel)
        ):
            mash_count += 1

    return mash_count >= max(1, (len(tokens) + 1) // 2)

ALLOWED_TYPES = {
    "Brute Force Attack",
    "Phishing Attack",
    "Malware Infection",
    "DDoS Attack",
    "Ransomware",
    "SQL Injection",
    "Data Exfiltration",
    "Credential Stuffing",
    "Unknown",
    "Invalid Input",
}

ALLOWED_SEVERITIES = {"Low", "Medium", "High", "Critical"}


def _keyword_analyze(incident):
    text = incident.lower()

    incident_type = "Unknown"
    severity = "Low"

    if "login" in text or "password" in text:
        incident_type = "Brute Force Attack"
        severity = "High"
    elif "email" in text or "phishing" in text:
        incident_type = "Phishing Attack"
        severity = "Medium"
    elif "malware" in text or "trojan" in text:
        incident_type = "Malware Infection"
        severity = "High"
    elif "ddos" in text:
        incident_type = "DDoS Attack"
        severity = "High"
    elif "ransomware" in text:
        incident_type = "Ransomware"
        severity = "Critical"
    elif "sql" in text:
        incident_type = "SQL Injection"
        severity = "High"
    elif "data leak" in text or "data theft" in text or "exfiltrat" in text or "external server" in text:
        incident_type = "Data Exfiltration"
        severity = "Critical"
    elif "credential stuffing" in text:
        incident_type = "Credential Stuffing"
        severity = "High"

    if incident_type == "Unknown" and _looks_like_gibberish(incident):
        return {
            "incident_type": "Invalid Input",
            "severity": "Low",
            "confidence": 0.95,
        }

    return {
        "incident_type": incident_type,
        "severity": severity,
        "confidence": 0.87,
    }


def analyze(incident):
    llm_used = is_llm_enabled()
    llm_result = call_json_llm(
        system_prompt=(
            "You are a cybersecurity SOC analyst. Classify the incident into JSON with keys: "
            "'incident_type' (one of: Brute Force Attack, Phishing Attack, Malware Infection, "
            "DDoS Attack, Ransomware, SQL Injection, Data Exfiltration, Credential Stuffing, "
            "Unknown, Invalid Input), 'severity' (Low, Medium, High, Critical), "
            "'confidence' (number between 0 and 1), and 'summary' (brief 1-sentence summary). "
            "Use 'Invalid Input' only if the input is gibberish or unrelated to cybersecurity."
        ),
        user_prompt=f"Incident description:\n{incident}",
    )

    if llm_result:
        incident_type = llm_result.get("incident_type", "Unknown")
        severity = llm_result.get("severity", "Low")
        confidence = llm_result.get("confidence", 0.85)
        if incident_type in ALLOWED_TYPES and severity in ALLOWED_SEVERITIES:
            try:
                conf_val = round(min(max(float(confidence), 0.0), 1.0), 2)
            except (TypeError, ValueError):
                conf_val = 0.85

            output = {
                "incident_type": incident_type,
                "severity": severity,
                "confidence": conf_val,
            }
            if isinstance(llm_result.get("summary"), str) and llm_result["summary"].strip():
                output["summary"] = llm_result["summary"].strip()
            return output

    result = _keyword_analyze(incident)
    if llm_used:
        result["fallback"] = recovery_message()
    return result
