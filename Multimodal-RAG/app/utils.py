
import hashlib
import json
import ipaddress
import socket

from urllib.parse import urlparse, urldefrag, urlunparse


def make_id(value):

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()[:24]


def write_jsonl(path, records):

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(path, "w", encoding="utf-8") as file:

        for record in records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )


def read_jsonl(path):

    if not path.exists():
        return []

    with open(path, encoding="utf-8") as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def normalize_start_url(value):

    value = value.strip()

    if not value.startswith(("http://", "https://")):
        value = "https://" + value

    parsed = urlparse(value)

    if not parsed.hostname:
        raise ValueError("Invalid domain")

    if parsed.username or parsed.password:
        raise ValueError("URL credentials are not allowed")

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS website crawling is supported")

    return value.rstrip("/")


def is_public_host(host):

    try:

        addresses = socket.getaddrinfo(
            host,
            None,
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        for address in addresses:

            ip = ipaddress.ip_address(
                address[4][0]
            )

            if not ip.is_global:
                return False

        return True

    except (OSError, ValueError):

        return False


def normalize_url(url, allowed_hosts):

    url, _ = urldefrag(url)

    parsed = urlparse(url)

    if parsed.scheme != "https":
        return None

    if not parsed.hostname:
        return None

    if parsed.username or parsed.password:
        return None

    if parsed.hostname.lower() not in allowed_hosts:
        return None

    return urlunparse((
        "https",
        parsed.netloc.lower(),
        parsed.path or "/",
        "",
        parsed.query,
        ""
    ))


def safe_filename(value):

    return make_id(value)
