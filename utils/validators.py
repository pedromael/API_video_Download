from urllib.parse import urlsplit

SUPPORTED_DOMAINS = (
    "youtube.com",
    "youtu.be",
    "vimeo.com",
    "dailymotion.com",
    "twitch.tv",
    "facebook.com",
    "fb.watch",
    "instagram.com",
    "tiktok.com",
    "x.com",
    "twitter.com",
)


def validate_url(url: str) -> tuple[bool, str | None]:
    if not isinstance(url, str) or not url.strip():
        return False, "URL é obrigatória."

    url = url.strip()

    if len(url) > 2048:
        return False, "URL muito longa."

    try:
        parsed = urlsplit(url)
        hostname = (parsed.hostname or "").rstrip(".").lower()
        port = parsed.port
    except ValueError:
        return False, "URL inválida."

    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https"):
        return False, "URL deve utilizar http ou https."

    if (
        not hostname
        or parsed.username is not None
        or parsed.password is not None
    ):
        return False, "URL inválida."

    expected_port = 443 if scheme == "https" else 80
    if port is not None and port != expected_port:
        return False, "A URL deve utilizar a porta padrão da plataforma."

    if not any(
        hostname == domain or hostname.endswith(f".{domain}")
        for domain in SUPPORTED_DOMAINS
    ):
        return False, "URL pertence a uma plataforma não suportada."

    return True, None


def sanitize_string(value: str, max_length: int = 500) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()[:max_length]
