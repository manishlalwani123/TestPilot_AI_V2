import ipaddress
import socket
from urllib.parse import urlparse
from config import ALLOW_PRIVATE_TARGETS


def validate_target(raw_url: str) -> str:
    url = raw_url.strip()
    initial = urlparse(url)
    if initial.scheme and initial.scheme.lower() not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS website URLs are allowed.")
    if not initial.scheme:
        url = "https://" + url
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Enter a valid HTTP or HTTPS website URL.")
    if parsed.username or parsed.password:
        raise ValueError("URLs containing usernames or passwords are not allowed.")
    if not ALLOW_PRIVATE_TARGETS:
        host = parsed.hostname.lower()
        if host in {"localhost", "localhost.localdomain"}:
            raise ValueError("Local and private network targets are blocked by default.")
        try:
            addresses = {item[4][0] for item in socket.getaddrinfo(host, None)}
            for address in addresses:
                ip = ipaddress.ip_address(address)
                if not ip.is_global:
                    raise ValueError("Local and private network targets are blocked by default.")
        except socket.gaierror as exc:
            raise ValueError("The website hostname could not be resolved.") from exc
    return url
