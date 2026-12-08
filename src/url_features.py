import re
from urllib.parse import urlparse

FEATURE_COLUMNS = [
    "having_IP_Address", "URL_Length", "Shortining_Service", "having_At_Symbol",
    "double_slash_redirecting", "Prefix_Suffix", "having_Sub_Domain",
    "SSLfinal_State", "port", "HTTPS_token",
]

SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd",
              "buff.ly", "rebrand.ly", "cutt.ly", "tiny.cc"}
IP_RE = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$")


def extract_features(url: str) -> dict:
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")
    url = url.strip()
    full = url if "://" in url else "http://" + url
    try:
        parsed = urlparse(full)
        host = (parsed.hostname or "").lower()
        port = parsed.port
    except ValueError:
        raise ValueError("Could not read this link.")
    if not host:
        raise ValueError("No website name found in this link.")

    n = len(url)
    h = host[4:] if host.startswith("www.") else host
    dots = h.count(".")

    return {
        "having_IP_Address":        -1 if IP_RE.match(host) else 1,
        "URL_Length":               1 if n < 54 else (0 if n <= 75 else -1),
        "Shortining_Service":       -1 if host in SHORTENERS else 1,
        "having_At_Symbol":         -1 if "@" in url else 1,
        "double_slash_redirecting": -1 if full.rfind("//") > 7 else 1,
        "Prefix_Suffix":            -1 if "-" in host else 1,
        "having_Sub_Domain":        1 if dots <= 1 else (0 if dots == 2 else -1),
        "SSLfinal_State":           1 if parsed.scheme == "https" else -1,
        "port":                     -1 if (port is not None and port not in (80, 443)) else 1,
        "HTTPS_token":              -1 if "https" in host else 1,
    }