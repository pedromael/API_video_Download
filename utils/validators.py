import re
from urllib.parse import urlparse

URL_PATTERN = re.compile(
    r"^https?://"
    r"(www\.)?"
    r"(youtube\.com|youtu\.be|vimeo\.com|dailymotion\.com|"
    r"twitch\.tv|facebook\.com|instagram\.com|tiktok\.com|x\.com|twitter\.com"
    r")",
    re.IGNORECASE,
)


def validate_url(url: str) -> tuple[bool, str | None]:
    if not url or not url.strip():
        return False, "URL é obrigatória."

    url = url.strip()

    if len(url) > 2048:
        return False, "URL muito longa."

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False, "URL deve utilizar http ou https."

    if not parsed.netloc:
        return False, "URL inválida."

    # if not URL_PATTERN.match(url):
    #     return False, "URL não é de uma plataforma suportada."

    return True, None


def sanitize_string(value: str, max_length: int = 500) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()[:max_length]
