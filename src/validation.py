"""URL input validation and structural feature extraction."""

import ipaddress
import re
from urllib.parse import urlparse

from src import config
from src.url_features import FEATURE_COLUMNS

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "goo.gl",
    "t.co",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "adf.ly",
    "cutt.ly",
    "rb.gy",
    "shorturl.at",
    "tiny.cc",
    "bit.do",
    "lnkd.in",
}

_HOST_LABEL_RE = re.compile(r"^[a-zA-Z0-9-]{1,63}$")


def _is_ip_address(host: str) -> bool:
    """Return True if host is an IPv4 or IPv6 literal."""
    cleaned = host.strip("[]")
    try:
        ipaddress.ip_address(cleaned)
        return True
    except ValueError:
        return False


def _is_valid_hostname(host: str) -> bool:
    """Validate that host is either an IP address or a dotted domain name."""
    if not host:
        return False
    if _is_ip_address(host):
        return True
    if "." not in host or host.startswith(".") or host.endswith(".") or ".." in host:
        return False
    labels = host.split(".")
    if len(labels[-1]) < 2 or labels[-1].isdigit():
        return False
    return all(
        _HOST_LABEL_RE.match(label) and not label.startswith("-") and not label.endswith("-")
        for label in labels
    )


def validate_url(raw_url: str) -> tuple[bool, str, str]:
    """Validate and normalize a user-supplied URL without fetching it.

    Returns (is_valid, normalized_url, error_message).
    """
    if not isinstance(raw_url, str):
        return False, "", "Please enter a web address as text."

    text = raw_url.strip()
    if not text:
        return False, "", "Please enter or paste a link first."

    if len(text) > config.MAX_URL_LENGTH:
        return (
            False,
            "",
            f"This link is too long (maximum {config.MAX_URL_LENGTH} characters).",
        )

    if any(ch.isspace() for ch in text):
        return False, "", "Links cannot contain spaces or line breaks."

    lowered = text.lower()
    if "://" in text:
        scheme = lowered.split("://", 1)[0]
        if scheme not in {"http", "https"}:
            return False, "", "Only http:// and https:// web links are supported."
        candidate = text
    else:
        if ":" in text.split("/", 1)[0] and lowered.startswith(
            ("javascript:", "data:", "file:", "vbscript:", "mailto:", "ftp:")
        ):
            return False, "", "Only http:// and https:// web links are supported."
        candidate = f"https://{text}"

    try:
        parsed = urlparse(candidate)
        port = parsed.port
    except ValueError:
        return False, "", "That link has an invalid host or port number."

    if port is not None and not (1 <= port <= 65535):
        return False, "", "Port number must be between 1 and 65535."

    host = (parsed.hostname or "").lower()
    if not _is_valid_hostname(host):
        return (
            False,
            "",
            "Please enter a valid web address (for example, https://example.com).",
        )

    return True, candidate, ""


def extract_url_features(url: str) -> dict[str, int]:
    """Extract the 10 structural URL features defined in src/url_features.py.

    Follows UCI Phishing conventions: 1 = safe signal, 0 = neutral/suspicious, -1 = phishing signal.
    Never opens or fetches the URL.
    """
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    scheme = (parsed.scheme or "").lower()
    is_ip = _is_ip_address(host)

    # 1. having_IP_Address
    having_ip = -1 if is_ip else 1

    # 2. URL_Length
    length = len(url)
    if length < 54:
        url_length = 1
    elif length <= 75:
        url_length = 0
    else:
        url_length = -1

    # 3. Shortining_Service
    is_shortener = any(
        host == domain or host.endswith(f".{domain}") for domain in SHORTENER_DOMAINS
    )
    shortening = -1 if is_shortener else 1

    # 4. having_At_Symbol
    at_symbol = -1 if "@" in url else 1

    # 5. double_slash_redirecting
    double_slash = -1 if url.rfind("//") > 7 else 1

    # 6. Prefix_Suffix
    prefix_suffix = -1 if "-" in host else 1

    # 7. having_Sub_Domain
    if is_ip:
        sub_domain = -1
    else:
        trimmed_host = host[4:] if host.startswith("www.") else host
        dot_count = trimmed_host.count(".")
        if dot_count <= 1:
            sub_domain = 1
        elif dot_count == 2:
            sub_domain = 0
        else:
            sub_domain = -1

    # 8. SSLfinal_State (text-only inspection, never opens the site)
    if scheme == "https":
        ssl_state = 1
    elif scheme == "http":
        ssl_state = -1
    else:
        ssl_state = 0

    # 9. port
    try:
        port_num = parsed.port
    except ValueError:
        port_num = -1
    port_feature = -1 if (port_num is not None and port_num not in (80, 443)) else 1

    # 10. HTTPS_token
    https_token = -1 if "https" in host else 1

    raw_features = {
        "having_IP_Address": having_ip,
        "URL_Length": url_length,
        "Shortining_Service": shortening,
        "having_At_Symbol": at_symbol,
        "double_slash_redirecting": double_slash,
        "Prefix_Suffix": prefix_suffix,
        "having_Sub_Domain": sub_domain,
        "SSLfinal_State": ssl_state,
        "port": port_feature,
        "HTTPS_token": https_token,
    }

    return {col: raw_features[col] for col in FEATURE_COLUMNS}


def check_feature_alignment(features: dict[str, int]) -> bool:
    """Verify extracted feature keys match src.url_features.FEATURE_COLUMNS in exact order."""
    return list(features.keys()) == list(FEATURE_COLUMNS)