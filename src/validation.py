from src import config

MAX_LEN = config.MAX_URL_LENGTH


def validate_url(raw: str) -> tuple[bool, str, str]:
    s = (raw or "").strip()
    if not s:
        return False, "", "Please paste a link first."
    if len(s) > MAX_LEN:
        return False, "", "That link is too long to check. Please paste just the link."
    if any(ch.isspace() for ch in s):
        return False, "", "A link cannot contain spaces. Please paste only the link."
    if "://" in s and not s.lower().startswith(("http://", "https://")):
        return False, "", "Only web links (http or https) can be checked."
    if "." not in s:
        return False, "", "That does not look like a web link."
    return True, s, ""