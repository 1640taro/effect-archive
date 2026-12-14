import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path.home() / "Projects/effect-archive-work/snapchat-raw.html"
OUTPUT = ROOT / "data/snapchat.json"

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

    for tile in re.finditer(r'"tiles"\s*:\s*', payload):
        try:
            items, _ = decoder.raw_decode(
                payload[tile.end():]
            )
        except ValueError:
            continue

        if not isinstance(items, list):
            continue

        for item in items:
            if not isinstance(item, dict):
                continue

            if not all(item.get(k) for k in (
                "id", "name", "unlockUrl", "thumbnailUrl"
            )):
                continue

            lens_id = str(item["id"])

            found[lens_id] = {
                "id": lens_id,
                "title": item["name"],
                "original_title": item["name"],
                "platform": "Snapchat",
                "type": "lens",
                "tags": [],
                "url": item["unlockUrl"],
                "thumbnail": item["thumbnailUrl"],
                "icon": item.get("iconUrl", ""),
                "creator": item.get("creatorName", "")
            }

if not found:
    raise SystemExit("ERROR: No Snapchat lenses found.")

old = {}

if OUTPUT.exists():
    for item in json.loads(
        OUTPUT.read_text(encoding="utf-8")
    ):
        old[item["id"]] = item

merged = dict(found)

for lens_id, item in old.items():
    if lens_id not in merged:
        merged[lens_id] = item

OUTPUT.parent.mkdir(exist_ok=True)

OUTPUT.write_text(
    json.dumps(
        list(merged.values()),
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("Fetched :", len(found))
print("New     :", len(set(found) - set(old)))
print("Total   :", len(merged))
print("Saved   :", OUTPUT)
