import re
import ipaddress
from urllib.parse import urlparse

# ---------------- Message rules: (points, title, keywords) ----------------
MESSAGE_RULES = [
    (15, "Urgent or pressuring language",
     ["urgent", "urgently", "immediately", "right now", "within 24 hours",
      "last warning", "final notice", "expires today", "act now",
      "blocked", "suspended", "deactivated"]),
    (30, "Asks for sensitive information",
     ["otp", "one time password", "pin", "password", "cvv", "card number",
      "net banking", "login details"]),
    (15, "Offers a prize, refund or reward",
     ["lottery", "you have won", "winner", "prize", "reward points",
      "cashback", "refund", "claim now", "free gift"]),
    (20, "Asks you to pay a fee or send money",
     ["pay fee", "processing fee", "registration fee", "send money",
      "gift card", "upi pin", "transfer"]),
    (20, "Threatens legal action or arrest",
     ["arrest", "legal action", "police", "court", "fir", "penalty",
      "digital arrest", "narcotics"]),
    (10, "Mentions a bank, government body or KYC update",
     ["sbi", "hdfc", "icici", "axis bank", "paytm", "phonepe", "rbi",
      "income tax", "customs", "fedex", "dhl", "india post", "kyc",
      "aadhaar", "pan card"]),
    (25, "Asks you to install an app or share your screen",
     ["anydesk", "teamviewer", "quicksupport", ".apk", "install this app",
      "download the app", "screen share"]),
]

# ---------------- URL rules ----------------
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly",
              "rb.gy", "ow.ly", "shorturl.at", "tiny.cc"}
RISKY_TLDS = {"xyz", "top", "click", "loan", "work", "tk", "gq", "ml", "cf",
              "icu", "buzz", "zip", "country", "support"}
URL_KEYWORDS = ["login", "signin", "verify", "secure", "update", "kyc",
                "account", "wallet", "bank", "confirm"]
BRANDS = {
    "sbi": ("sbi.co.in", "onlinesbi.sbi", "sbi.bank.in"),
    "hdfc": ("hdfcbank.com",),
    "icici": ("icicibank.com",),
    "axis": ("axisbank.com",),
    "paytm": ("paytm.com",),
    "phonepe": ("phonepe.com",),
    "amazon": ("amazon.in", "amazon.com"),
    "flipkart": ("flipkart.com",),
    "google": ("google.com",),
    "paypal": ("paypal.com",),
    "microsoft": ("microsoft.com",),
    "apple": ("apple.com",),
    "facebook": ("facebook.com",),
    "instagram": ("instagram.com",),
    "whatsapp": ("whatsapp.com",),
}

URL_PATTERN = re.compile(r"(https?://[^\s<>\"']+|www\.[^\s<>\"']+)", re.I)
HOST_PATTERN = re.compile(r"^[a-z0-9.-]+$")


def _hits(text, words):
    found = []
    for w in words:
        if re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", text):
            found.append(w)
    return found


def _severity(points):
    return "high" if points >= 25 else "medium" if points >= 15 else "low"


def _is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


# ---------------- URL analysis ----------------
def _url_findings(raw):
    """Returns (findings, host) or (None, None) if not a valid address."""
    raw = raw.strip()
    if not raw or len(raw) > 2000 or re.search(r"\s", raw):
        return None, None

    had_scheme = bool(re.match(r"^[a-z][a-z0-9+.-]*://", raw, re.I))
    if had_scheme and not raw.lower().startswith(("http://", "https://")):
        return None, None

    try:
        parsed = urlparse(raw if had_scheme else "http://" + raw)
        host = (parsed.hostname or "").lower()
    except ValueError:
        return None, None

    if not host or not (HOST_PATTERN.match(host) or _is_ip(host)):
        return None, None
    if "." not in host and not _is_ip(host):
        return None, None

    f = []  # (points, title, detail)
    path_and_host = host + parsed.path.lower()

    if _is_ip(host):
        f.append((30, "Uses a raw IP address",
                  "Genuine banks and shops use proper domain names, not numbers."))
    if parsed.username is not None:
        f.append((25, "Contains '@' before the domain",
                  "This trick hides the real destination of the link."))
    if "xn--" in host:
        f.append((25, "Uses look-alike (punycode) characters",
                  "The domain may imitate a trusted name using foreign letters."))
    if host in SHORTENERS:
        f.append((15, "Shortened link",
                  "The real destination is hidden behind a short link."))
    tld = host.rsplit(".", 1)[-1]
    if tld in RISKY_TLDS:
        f.append((15, f"Unusual domain ending (.{tld})",
                  "This ending is often used by throwaway scam websites."))
    if had_scheme and raw.lower().startswith("http://"):
        f.append((10, "Not using HTTPS",
                  "The connection is not encrypted. Never enter details here."))
    if host.count(".") >= 4:
        f.append((10, "Too many subdomains",
                  "Scammers stack words in front of the domain to look genuine."))
    if host.count("-") >= 2:
        f.append((10, "Many hyphens in the domain",
                  "Long hyphenated names are common in fake websites."))
    kw = _hits(path_and_host, URL_KEYWORDS)
    if kw:
        f.append((10, "Sensitive words in the address",
                  "Found: " + ", ".join(kw) + ". Fake sites often use these."))
    if len(raw) > 100:
        f.append((5, "Very long address",
                  "Long addresses can hide the real destination."))

    # Brand imitation: brand name appears but the domain is not official
    tokens = re.split(r"[.\-_]", host)
    for brand, official in BRANDS.items():
        if brand in tokens and not any(host == d or host.endswith("." + d) for d in official):
            f.append((35, f"May be imitating {brand.title()}",
                      f"The name '{brand}' appears, but the domain is not the "
                      f"official one ({official[0]})."))
            break

    return f, host


# ---------------- Result builder ----------------
def _next_steps(level, kind):
    if level == "high":
        steps = [
            "Do not click any links, open attachments or reply.",
            "Never share OTPs, PINs or passwords. Genuine organisations do not ask for them.",
            "If you already clicked or shared details, call your bank immediately and change your passwords.",
            "Report it at cybercrime.gov.in or call 1930 (India).",
            "Block the sender and delete the message.",
        ]
    elif level == "medium":
        steps = [
            "Do not click links or reply until you have verified it.",
            "Contact the organisation using the number on its official website or app, not the one in the message.",
            "Never share OTPs, PINs or passwords.",
            "If it still feels wrong, report it and block the sender.",
        ]
    else:
        steps = [
            "No obvious warning signs were found, but this does not guarantee it is safe.",
            "Type the official website address yourself instead of clicking links.",
            "Be careful if it later asks for money, OTPs or passwords.",
        ]
    return steps


def _finish(findings, kind):
    score = min(100, sum(p for p, _, _ in findings))
    level = "high" if score >= 45 else "medium" if score >= 20 else "low"
    return {
        "risk_level": level,
        "score": score,
        "indicators": [
            {"title": t, "detail": d, "severity": _severity(p)}
            for p, t, d in sorted(findings, key=lambda x: -x[0])
        ],
        "next_steps": _next_steps(level, kind),
    }


# ---------------- Public functions ----------------
def analyze_url(raw):
    findings, host = _url_findings(raw)
    if findings is None:
        return None
    return _finish(findings, "url")


def analyze_message(text):
    lowered = text.lower()
    findings = []

    for points, title, words in MESSAGE_RULES:
        found = _hits(lowered, words)
        if found:
            findings.append((points, title, "Found: " + ", ".join(found)))

    # Check up to 3 links inside the message
    seen = set()
    for link in URL_PATTERN.findall(text)[:3]:
        link_findings, host = _url_findings(link.rstrip(".,);"))
        if link_findings is None or host in seen:
            continue
        seen.add(host)
        if not link_findings:
            findings.append((5, f"Contains a link ({host})",
                             "Links in unexpected messages should be treated with care."))
        for p, t, d in link_findings:
            findings.append((p, f"Link {host}: {t}", d))

    return _finish(findings, "message")