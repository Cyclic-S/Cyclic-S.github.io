"""Check only the site's public, known URLs using validated HTTPS."""
import json
import re
import socket
import ssl
import time
from urllib.request import urlopen

host = "cyclic.space"
base = "https://" + host


def fetch(url):
    with urlopen(url, timeout=12) as response:
        if response.status != 200 or response.url != url:
            raise ValueError("Unexpected status or redirect")
        return response.read(1_000_000).decode()


def check():
    home = fetch(base + "/")
    if "Cyclic" not in home or "Sitemap" not in fetch(base + "/sitemap/"):
        raise ValueError("Site content missing")
    if "GPTBot" not in fetch(base + "/robots.txt"):
        raise ValueError("Crawler policy missing")
    urls = re.findall(r'(?:src|href)=["\'](?:https://cyclic\.space)?(/assets/[^"\']+\?v=[a-f0-9]{16})', home)
    if not any(".js?" in url for url in urls) or not any(".css?" in url for url in urls):
        raise ValueError("Missing versioned JavaScript or CSS")
    for url in set(urls):
        if not fetch(base + url).strip():
            raise ValueError("Empty static asset")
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
