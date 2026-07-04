print("Welcome to the Phishing Link Scanner!")

from urllib.parse import urlparse

SUSPICIOUS_KEYWORDS = [
    "login", "verify", "update", "secure", "account",
    "bank", "password", "confirm", "signin", "payment",
    "support", "ebay", "paypal", "appleid", "amazon"
]

URL_SHORTENERS = [
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd",
    "ow.ly", "rebrand.ly", "buff.ly"
]

RISKY_TLDS = [
    "zip", "review", "top", "loan", "click", "gq", "racing",
    "country", "work", "party", "date", "trade", "science",
    "xyz", "site", "online", "pw"
]

MAX_URL_LENGTH = 75


def normalize_url(url: str) -> str:
    """Ensure the URL has a valid scheme for parsing."""
    url = url.strip()
    if not url:
        return ""
    if url.startswith("//"):
        url = "https:" + url
    if not urlparse(url).scheme:
        url = "https://" + url
    return url


def is_ip_address(domain: str) -> bool:
    """Detect whether the domain is a raw IPv4 address."""
    parts = domain.split(".")
    if len(parts) != 4:
        return False
    return all(part.isdigit() and 0 <= int(part) <= 255 for part in parts)


def scan_url(url: str) -> tuple[int, list[str]]:
    """Evaluate URL risk and return a score plus warning messages."""
    warnings: list[str] = []
    score = 0

    normalized = normalize_url(url)
    if not normalized:
        warnings.append("No URL provided.")
        return score, warnings

    parsed = urlparse(normalized)
    domain = parsed.netloc.lower()
    path = parsed.path.lower()
    query = parsed.query.lower()
    full_url = normalized.lower()

    if parsed.scheme not in {"http", "https"}:
        score += 1
        warnings.append(f"Unexpected URL scheme: {parsed.scheme}")

    if parsed.scheme != "https":
        score += 1
        warnings.append("URL does not use HTTPS.")

    if not domain:
        warnings.append("URL is malformed or missing a domain.")
        return score, warnings

    if "@" in full_url:
        score += 2
        warnings.append("URL contains '@', which can hide the real destination.")

    if is_ip_address(domain):
        score += 2
        warnings.append("URL uses an IP address instead of a domain name.")

    if domain.startswith("xn--") or ".xn--" in domain:
        score += 2
        warnings.append("Domain uses Punycode or internationalized characters.")

    if any(shortener in domain for shortener in URL_SHORTENERS):
        score += 2
        warnings.append("URL uses a link shortener.")

    if any(keyword in full_url for keyword in SUSPICIOUS_KEYWORDS):
        score += 1
        warnings.append("URL contains suspicious keywords.")

    if any(domain.endswith("." + tld) or domain == tld for tld in RISKY_TLDS):
        score += 1
        warnings.append("URL uses a high-risk or uncommon top-level domain.")

    if ".-" in domain or "-." in domain:
        score += 1
        warnings.append("Domain contains suspicious punctuation.")

    if domain.count(".") >= 3:
        score += 1
        warnings.append("URL includes multiple subdomains, which is a common phishing pattern.")

    if "-" in domain:
        score += 1
        warnings.append("Domain contains a hyphen, which can be used in fake or confusing URLs.")

    if len(normalized) > MAX_URL_LENGTH:
        score += 1
        warnings.append("URL is very long and may be attempting to hide malicious content.")

    if path and any(keyword in path for keyword in SUSPICIOUS_KEYWORDS):
        score += 1
        warnings.append("The path portion of the URL contains suspicious keywords.")

    if query and any(keyword in query for keyword in SUSPICIOUS_KEYWORDS):
        score += 1
        warnings.append("The query string contains suspicious keywords.")

    if parsed.fragment:
        warnings.append("URL includes a fragment identifier (#). This is not always suspicious but can be used to obscure redirects.")

    return score, warnings


def format_risk_level(score: int) -> str:
    """Return a human-friendly risk description."""
    if score <= 1:
        return "Low"
    if score <= 4:
        return "Medium"
    return "High"


def print_scan_results(url: str, score: int, warnings: list[str]) -> None:
    """Print the scan results in a readable format."""
    print("\nScan Results")
    print("------------")
    print(f"Scanned URL: {url}")
    print(f"Risk Level: {format_risk_level(score)} ({score} point{'s' if score != 1 else ''})")

    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"- {warning}")
    else:
        print("No obvious warning signs found.")

    if score >= 5:
        print("\nAdvice: Avoid interacting with this link until you can verify the sender and destination.")
    elif score >= 3:
        print("\nAdvice: Treat this link with caution and verify the destination before clicking.")
    else:
        print("\nAdvice: The link appears low risk, but always verify unexpected URLs before visiting.")


def main() -> None:
    print("Phishing Link Scanner")
    print("Type 'quit' or press Enter on a blank line to exit.")

    while True:
        url = input("\nEnter a URL to scan: ").strip()
        if not url or url.lower() in {"quit", "exit"}:
            print("Exiting scanner.")
            break

        score, warnings = scan_url(url)
        print_scan_results(url, score, warnings)


if __name__ == "__main__":
    main()
