import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
WORK = Path.home() / "Projects/effect-archive-work"
STATE = WORK / "indexnow-state.json"

BASE = "https://kintokido.com"
KEY = "9e51419129664018a7ae5a1126d97d3a"
ENDPOINT = "https://api.indexnow.org/indexnow"

WORK.mkdir(parents=True, exist_ok=True)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def fetch(url):
    req = Request(
        url,
        headers={
            "User-Agent": "Kintokido-IndexNow/1.0",
            "Cache-Control": "no-cache",
        },
    )
    with urlopen(req, timeout=20) as response:
        return response.read()


def published(url, expected):
    try:
        return digest(fetch(url)) == expected
    except Exception:
        return False


def save_state(state):
    temp = STATE.with_suffix(".tmp")
    temp.write_text(
        json.dumps(state, indent=2),
        encoding="utf-8",
    )
    temp.replace(STATE)


sitemap = ROOT / "sitemap.xml"
tree = ET.parse(sitemap)

urls = [
    node.text.strip()
    for node in tree.findall(".//{*}loc")
    if node.text
]

if not urls:
    raise SystemExit("ERROR: Empty sitemap.")

current = {}

for url in urls:
    parsed = urlparse(url)

    if parsed.netloc != "kintokido.com":
        raise SystemExit("ERROR: Unexpected host.")

    page = ROOT / parsed.path.lstrip("/")
    if not parsed.path.endswith(".html"):
        page = page / "index.html"

    if not page.is_file():
        raise SystemExit("ERROR: Missing page: " + str(page))

    current[url] = digest(page.read_bytes())

previous = {}

if STATE.exists():
    previous = json.loads(
        STATE.read_text(encoding="utf-8")
    )

added = set(current) - set(previous)
removed = set(previous) - set(current)

changed = {
    url for url in current.keys() & previous.keys()
    if current[url] != previous[url]
}

pending = sorted(added | removed | changed)

print("=== IndexNow ===", flush=True)
print("New URLs:", len(added), flush=True)
print("Changed URLs:", len(changed), flush=True)
print("Removed URLs:", len(removed), flush=True)

if not pending:
    print("No changes. Nothing to notify.")
    raise SystemExit(0)

# Wait for GitHub Pages deployment.
expected_sitemap = digest(sitemap.read_bytes())

for attempt in range(20):
    if published(BASE + "/sitemap.xml", expected_sitemap):
        break

    print("Waiting for GitHub Pages...", flush=True)
    time.sleep(30)
else:
    raise SystemExit(
        "WARNING: Deployment not confirmed. Retry next time."
    )

# Verify individual pages before notification.
ready = []

for url in pending:
    if url in current:
        if published(url, current[url]):
            ready.append(url)
    else:
        try:
            content = fetch(url).decode("utf-8", errors="replace")
            if "noindex" in content.lower():
                ready.append(url)
        except HTTPError as error:
            if error.code in (404, 410):
                ready.append(url)
        except Exception:
            pass

print("Ready URLs:", len(ready), flush=True)
print("Deferred URLs:", len(pending) - len(ready), flush=True)

if not ready:
    raise SystemExit("No verified changes. Retry next time.")

# Submit in batches.
for start in range(0, len(ready), 100):
    batch = ready[start:start + 100]

    payload = {
        "host": "kintokido.com",
        "key": KEY,
        "keyLocation": BASE + "/" + KEY + ".txt",
        "urlList": batch,
    }

    req = Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json; charset=utf-8",
        },
        method="POST",
    )

    with urlopen(req, timeout=60) as response:
        status = response.status

    print("IndexNow HTTP:", status, flush=True)

    if status not in (200, 202):
        raise SystemExit("WARNING: Notification failed.")

    for url in batch:
        if url in current:
            previous[url] = current[url]
        else:
            previous.pop(url, None)

    save_state(previous)

    print("Submitted:", len(batch), flush=True)

print("=== IndexNow complete ===")
