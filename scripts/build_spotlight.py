import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path.home() / "Projects/effect-archive-work/snapchat-raw.html"
OUTPUT = ROOT / "data/spotlight.json"

html = SOURCE.read_text(encoding="utf-8")
decoder = json.JSONDecoder()
found = {}

for match in re.finditer(
    r'self\.__next_f\.push\((.*?)\)</script>',
    html,
    re.S
):
    try:
        chunk = json.loads(match.group(1))
    except ValueError:
        continue

    if len(chunk) < 2 or not isinstance(chunk[1], str):
        continue

    payload = chunk[1]

    for obj in re.finditer(
        r'\{\s*"@context"\s*:', payload
    ):
        try:
            item, _ = decoder.raw_decode(
                payload[obj.start():]
            )
        except ValueError:
            continue

        if item.get("@type") != "VideoObject":
            continue

        url = item.get("url", "")

        if "/@torinohito/spotlight/" not in url:
            continue

        vid = url.split("/")[-1].split("?")[0]
        original = item.get("name", "")
        title = re.sub(r"#[\w]+", "", original).strip()

        thumbnail = item.get("thumbnailUrl", "")
        if isinstance(thumbnail, list):
            thumbnail = thumbnail[0] if thumbnail else ""

        tags = re.findall(r"#([\w]+)", original)

        found[vid] = {
            "id": vid,
            "title": title or original or "Spotlight",
            "original_title": original,
            "platform": "Snapchat",
            "type": "spotlight",
            "url": url,
            "thumbnail": thumbnail,
            "description": item.get("description", ""),
            "date": item.get("uploadDate", ""),
            "tags": tags,
            "keywords": item.get("keywords", [])
        }

if not found:
    raise SystemExit("ERROR: No Spotlight videos found.")

old = {}

if OUTPUT.exists():
    for item in json.loads(
        OUTPUT.read_text(encoding="utf-8")
    ):
        old[item["id"]] = item

merged = dict(old)
merged.update(found)

items = sorted(
    merged.values(),
    key=lambda x: x.get("date", ""),
    reverse=True
)

OUTPUT.parent.mkdir(exist_ok=True)

OUTPUT.write_text(
    json.dumps(items, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("Fetched :", len(found))
print("New     :", len(set(found) - set(old)))
print("Total   :", len(items))
print("Saved   :", OUTPUT)

print("\n=== Latest 10 Spotlight videos ===")

for item in items[:10]:
    print(item["date"][:10], "|", item["title"])
