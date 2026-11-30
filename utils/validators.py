import ipaddress
import socket
from urllib.parse import urlsplit


def _resolves_to_public_addresses(hostname: str, port: int | None) -> bool:
    try:
        address = ipaddress.ip_address(hostname)
        return address.is_global
    except ValueError:
        pass

    try:
        results = socket.getaddrinfo(
            hostname,
            port or 443,
            type=socket.SOCK_STREAM,
        )
    except OSError:
        return False

    addresses = set()
    for result in results:
        try:
            addresses.add(ipaddress.ip_address(result[4][0]))
        except ValueError:
            return False

    return bool(addresses) and all(address.is_global for address in addresses)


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

    if not _resolves_to_public_addresses(hostname, port):
        return False, "O domínio não resolve para endereços públicos válidos."

    return True, None


def sanitize_string(value: str, max_length: int = 500) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()[:max_length]
