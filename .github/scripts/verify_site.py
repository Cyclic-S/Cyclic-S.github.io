"""Prepare the Jekyll artifact. Run from the repository root before upload."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit, unquote

root = Path("_site").resolve()
origin = "https://cyclic.space/"
if "mailto:" not in (root / "index.html").read_text():
    raise SystemExit("Missing contact link on homepage")

versions = {}
pages = []
private_dirs = {".git", ".github", ".aws", ".ssh", "private", "drafts"}
private_files = {".npmrc", ".htpasswd", ".htaccess", "_config.yml", "_config.dev.yml"}
for file in root.rglob("*"):
    path = file.relative_to(root)
    if file.is_symlink() or any(part.lower() in private_dirs for part in path.parts):
        raise SystemExit(f"Unexpected public artifact: {path}")
    name = file.name.lower()
    if name.startswith(".env") or name in private_files:
        raise SystemExit(f"Unexpected public artifact: {path}")
    if file.is_dir():
        continue
    if file.suffix.lower() in {
        ".pem", ".key", ".pfx", ".p12", ".ipynb", ".py", ".aux", ".log", ".synctex",
        ".php", ".phtml", ".phar", ".sql", ".bak"
    } or name.endswith(".synctex.gz"):
        raise SystemExit(f"Unexpected public file: {path}")
    if file.suffix == ".html":
        pages.append(file)
    if path.parts[0] in {"assets", "images"} and file.suffix in {
        ".css", ".js", ".svg", ".png", ".ico", ".webp", ".jpg", ".jpeg"
    }:
        versions["/" + path.as_posix()] = sha256(file.read_bytes()).hexdigest()[:16]

# Browsers may request the root icon even when HTML specifies a versioned URL.
icon = (root / "images/favicon.ico").read_bytes()
if len(icon) < 22 or not icon.startswith(b"\x00\x00\x01\x00") or icon[4:6] == b"\x00\x00":
    raise SystemExit("Invalid source favicon")
fallback = root / "favicon.ico"
if fallback.exists() and fallback.read_bytes() != icon:
    raise SystemExit("Conflicting root favicon")
if not fallback.exists():
    fallback.write_bytes(icon)


def version(match):
    key = match["path"]
    if key not in versions:
        return match[0]
    return match["start"] + key + "?v=" + versions[key] + match["q"]


asset = re.compile(
    r'(?P<start>\b(?:href|src)=(?P<q>["\'])(?:https://cyclic\.space)?)'
    r'(?P<path>/(?:assets|images)/[^"\'?#]+)(?P=q)'
)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == "id" and value:
                self.ids.add(value)
            if name in {"href", "src"} and value:
                self.urls.append(value)


parsed = {}
for page in pages:
    html = asset.sub(version, page.read_text())
    page.write_text(html)
    parser = Links()
    parser.feed(html)
    parsed[page] = parser

for source, parser in parsed.items():
    base = origin + source.relative_to(root).as_posix()
    for url in parser.urls:
        target = urlsplit(urljoin(base, url))
        if target.scheme not in ("https", "http") or target.hostname != "cyclic.space":
            continue
        file = (root / unquote(target.path).lstrip("/")).resolve()
        if not file.is_relative_to(root):
            raise SystemExit("Invalid path")
        if file.is_dir():
            file /= "index.html"
        if not file.exists() and not file.suffix:
            file = file.with_suffix(".html")
        if not file.is_file():
            raise SystemExit(f"{source.name}: missing {target.path}")
        if target.fragment and file in parsed and unquote(target.fragment) not in parsed[file].ids:
            raise SystemExit(f"{source.name}: broken anchor on {target.path}")

print(f"Checked {len(pages)} pages and indexed {len(versions)} versioned assets")
