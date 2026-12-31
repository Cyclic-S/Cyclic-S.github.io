"""Check only the site's public, known URLs using validated HTTPS."""
from hashlib import sha256
import json
import re
import socket
import ssl
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

host = "cyclic.space"
base = "https://" + host


def fetch(url, *, binary=False):
    request = Request(url, headers={
        "User-Agent": "Cyclic-S-SiteHealth/1.0 (+https://github.com/Cyclic-S/Cyclic-S.github.io)"
    })
    try:
        response = urlopen(request, timeout=12)
    except HTTPError as error:
        print(f"{url}: HTTP {error.code}, edge request {error.headers.get('CF-Ray', '-')}")
        raise
    with response:
        if response.status != 200 or response.url != url:
            raise ValueError("Unexpected status or redirect")
        if url == base + "/":
            headers = response.headers
            if "max-age=2592000" not in headers.get("Strict-Transport-Security", ""):
                raise ValueError("Unexpected HSTS lifetime")
            for key in ("Content-Security-Policy", "Content-Security-Policy-Report-Only", "Permissions-Policy"):
                if not headers.get(key):
                    raise ValueError(f"Missing {key}")
            print("HSTS and browser policies present")
        if url.startswith(base + "/assets/"):
            print(url, response.headers.get("CF-Cache-Status", "unknown"))
        data = response.read(1_000_000)
        return data if binary else data.decode()


def check():
    home = fetch(base + "/")
    if "Cyclic" not in home or "Sitemap" not in fetch(base + "/sitemap/"):
        raise ValueError("Site content missing")
    if "GPTBot" not in fetch(base + "/robots.txt"):
        raise ValueError("Crawler policy missing")
    icon = fetch(base + "/favicon.ico", binary=True)
    if len(icon) < 22 or not icon.startswith(b"\x00\x00\x01\x00") or icon[4:6] == b"\x00\x00":
        raise ValueError("Invalid root favicon")
    print("Root favicon present")
    urls = re.findall(r'(?:src|href)=["\'](?:https://cyclic\.space)?(/assets/[^"\']+\?v=[a-f0-9]{16})', home)
    if not any(".js?" in url for url in urls) or not any(".css?" in url for url in urls):
        raise ValueError("Missing versioned JavaScript or CSS")
    for url in set(urls):
        asset = fetch(base + url, binary=True)
        if not asset.strip():
            raise ValueError("Empty static asset")
        if not sha256(asset).hexdigest().startswith(url.split("?v=")[1]):
            raise ValueError(f"Asset version mismatch: {url}")
    with socket.create_connection((host, 443), timeout=12) as sock:
        with ssl.create_default_context().wrap_socket(sock, server_hostname=host) as tls:
            expiry = ssl.cert_time_to_seconds(tls.getpeercert()["notAfter"])
            if expiry - time.time() < 7 * 86400:
                raise ValueError("Edge certificate expires within a week")
    result = json.loads(fetch("https://dns.google/resolve?name=cyclic.space&type=A"))
    if result["Status"] != 0 or not result.get("AD") or not result.get("Answer"):
        raise ValueError("DNSSEC validation failed")


for attempt in range(3):
    try:
        check()
        print("HTTPS, public pages, static assets, robots.txt and DNSSEC passed")
        break
    except (OSError, ValueError, KeyError) as error:
        if attempt == 2:
            raise
        print(f"Retrying after {type(error).__name__}")
        time.sleep(12)
