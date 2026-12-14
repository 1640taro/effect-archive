from archive_utils import merge_archive, save_archive
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent

source = Path.home() / "Projects/effect-archive-work/youtube-raw.json"

with source.open(encoding="utf-8") as f:
    entries = json.load(f)["entries"]

effects = []
seen = set()

# Non-effect videos
excluded = {
    "ZLrlbtmiRXk",  # The Pinch
}

for entry in entries:
    if not entry:
        continue

    vid = entry.get("id")
    if not vid or vid in excluded or vid in seen:
        continue

    seen.add(vid)

    original = entry.get("title", "")

    coded = bool(re.match(
        r"^D\d{8}-\d+\s*-", original
    ))

    title = re.sub(
        r"^D\d{8}-\d+\s*-\s*", "", original
    )

    tags = re.findall(r"#([\w]+)", title)

    title = re.sub(r"#[\w]+", "", title)
    title = re.sub(r"\s+", " ", title).strip()

    effects.append({
        "id": vid,
        "title": title or original,
        "original_title": original,
        "platform": "YouTube",
        "type": "demo" if coded else "showcase",
        "tags": tags,
        "thumbnail": (
            "https://i.ytimg.com/vi/"
            + vid + "/hqdefault.jpg"
        ),
        "url": "https://www.youtube.com/shorts/" + vid
    })

output = root / "data/effects.json"
output.parent.mkdir(exist_ok=True)

effects = merge_archive(
    output, effects, excluded
)

save_archive(output, effects)

print("Source videos:", len(entries))
print("Published candidates:", len(effects))
print("Output:", output)
