import re

IPV4_RE = re.compile(
    r"\b(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b"
)
URL_RE = re.compile(r"https?://[^\s<>'\"`]+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
HASH_RE = re.compile(r"\b(?:[a-fA-F0-9]{64}|[a-fA-F0-9]{40}|[a-fA-F0-9]{32})\b")
DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9-]+\.)+(?:com|net|org|io|gov|edu|ru|cn|xyz|info|biz|co)\b", re.IGNORECASE)


def extract_iocs(text: str) -> dict:
    """Extract common network and file indicators of compromise from incident text."""
    if not text:
        return {
            "ip_addresses": [],
            "urls": [],
            "domains": [],
            "emails": [],
            "hashes": [],
            "total_iocs": 0,
        }

    ips = sorted(set(IPV4_RE.findall(text)))
    urls = sorted(set(URL_RE.findall(text)))
    emails = sorted(set(EMAIL_RE.findall(text)))
    hashes = sorted(set(HASH_RE.findall(text)))

    email_domains = {email.split("@", 1)[1].lower() for email in emails}
    domains = sorted(
        {
            d.lower()
            for d in DOMAIN_RE.findall(text)
            if d.lower() not in email_domains
        }
    )

    total = len(ips) + len(urls) + len(domains) + len(emails) + len(hashes)

    return {
        "ip_addresses": ips,
        "urls": urls,
        "domains": domains,
        "emails": emails,
        "hashes": hashes,
        "total_iocs": total,
    }
