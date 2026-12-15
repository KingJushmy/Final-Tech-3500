def lookup(attack_type):

    database = {
    "Brute Force Attack": "T1110",
    "Phishing Attack": "T1566",
    "Malware Infection": "T1204",
    "DDoS Attack": "T1498",
    "Ransomware": "T1486",
    "SQL Injection": "T1190",
    "Data Exfiltration": "T1041",
    "Credential Stuffing": "T1110.004"
}

    return database.get(
        attack_type,
        "Unknown Technique"
    )