from archive_utils import merge_archive, save_archive
import json
import re
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path.home() / "Projects/effect-archive-work/tiktok-raw.json"
OUTPUT = ROOT / "data/tiktok.json"
THUMBS = ROOT / "assets/tiktok"

THUMBS.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(exist_ok=True)

data = json.loads(SOURCE.read_text(encoding="utf-8"))
entries = data.get("entries", [])

if not entries:
    raise SystemExit("ERROR: No TikTok videos found.")

effects = []
seen = set()
downloaded = 0
cached = 0
failed = 0

for entry in entries:

    if not entry:
        continue

    vid = str(entry.get("id") or "")

    if not vid.isdigit() or vid in seen:
        continue

    seen.add(vid)

    original = (
        entry.get("description")
        or entry.get("title")
        or ""
    ).strip()

    tags = re.findall(r"#([\w]+)", original)

    title = re.sub(r"#[\w]+", "", original)
    title = re.sub(r"\s+", " ", title).strip()

    timestamp = entry.get("timestamp")

    date = (
        datetime.fromtimestamp(
            timestamp, timezone.utc
        ).isoformat()
        if timestamp else ""
    )

    if not title:
        title = "TikTok Video"
        if date:
            title += " / " + date[:10]

    filename = vid + ".jpg"
    image_path = THUMBS / filename

    if image_path.exists() and image_path.stat().st_size > 0:
        cached += 1

    else:
        thumbnails = entry.get("thumbnails") or []

        cover = next(
            (t for t in thumbnails
             if t.get("id") == "cover"),
            None
        )

        image_url = (
            cover.get("url") if cover
            else entry.get("thumbnail")
        )

        try:
            if not image_url:
                raise ValueError("No thumbnail URL")

            req = urllib.request.Request(
                image_url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(
                req, timeout=20
            ) as response:

                if not response.headers.get(
                    "Content-Type", ""
                ).startswith("image/"):
                    raise ValueError("Not an image")

                image = response.read()

            if not image:
                raise ValueError("Empty image")

            temp = image_path.with_suffix(".tmp")
            temp.write_bytes(image)
            temp.replace(image_path)

            downloaded += 1
            print(
                f"[{len(seen)}/{len(entries)}] "
                f"Saved: {title[:60]}",
                flush=True
            )

            time.sleep(0.3)

        except Exception as error:
            failed += 1
            print(f"WARNING: {vid}: {error}")
            continue

    effects.append({
        "id": vid,
        "title": title,
        "original_title": original,
        "description": original,
        "platform": "TikTok",
        "type": "video",
        "tags": tags,
        "date": date,
        "thumbnail": "./assets/tiktok/" + filename,
        "url": (
            "https://www.tiktok.com/"
            "@torinohito.lens/video/" + vid
        )
    })

effects.sort(
    key=lambda x: x["date"],
    reverse=True
)

if not effects:
    raise SystemExit("ERROR: No usable TikTok videos.")

effects = merge_archive(OUTPUT, effects)

effects.sort(
    key=lambda x: x.get("date", ""),
    reverse=True
)

save_archive(OUTPUT, effects)

print("\n=== TikTok Archive ===")
print("Published  :", len(effects))
print("Downloaded :", downloaded)
print("Cached     :", cached)
print("Failed     :", failed)
print("Saved      :", OUTPUT)
