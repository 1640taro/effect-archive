#!/bin/bash
set -e

cd "$(dirname "$0")"

WORK="$HOME/Projects/effect-archive-work"
YTDLP="$HOME/.local/bin/yt-dlp"

mkdir -p "$WORK"

echo "=== Fetching YouTube Shorts ==="

"$YTDLP" --flat-playlist --skip-download \
  --dump-single-json \
  "https://www.youtube.com/@chantaro860/shorts/" \
  > "$WORK/youtube-raw.tmp.json"

python3 -m json.tool \
  "$WORK/youtube-raw.tmp.json" > /dev/null

mv "$WORK/youtube-raw.tmp.json" \
   "$WORK/youtube-raw.json"

python3 scripts/build_archive.py

echo "=== Fetching Snapchat ==="

if curl -fL --retry 2 --max-time 60 \
  "https://www.snapchat.com/@torinohito" \
  -o "$WORK/snapchat-raw.tmp.html"
then
    mv "$WORK/snapchat-raw.tmp.html" \
       "$WORK/snapchat-raw.html"

    echo "=== Building Snapchat Spotlight ==="
    python3 scripts/build_spotlight.py \
      || echo "WARNING: Keeping existing Spotlight data."

    echo "=== Building Snapchat Lenses ==="
    python3 scripts/build_snapchat.py \
      || echo "WARNING: Keeping existing Lens data."
else
    echo "WARNING: Snapchat fetch failed."
fi


echo "=== Fetching TikTok ==="

if "$YTDLP" --flat-playlist --skip-download \
    --dump-single-json \
    "https://www.tiktok.com/@torinohito.lens" \
    > "$WORK/tiktok-raw.tmp.json" \
    && python3 -m json.tool \
       "$WORK/tiktok-raw.tmp.json" > /dev/null
then
    mv "$WORK/tiktok-raw.tmp.json" \
       "$WORK/tiktok-raw.json"

    python3 scripts/build_tiktok.py \
      || echo "WARNING: TikTok build failed."
else
    echo "WARNING: Keeping existing TikTok data."
fi

echo "=== Building Effect Pages and Sitemap ==="
python3 scripts/build_pages.py

echo "=== Publishing ==="
git add scripts/build_pages.py
git add scripts/archive_utils.py
git add scripts/build_archive.py
git add -A -- effects/
git add index.html about.html sitemap.xml


git add data/effects.json
git add data/snapchat.json
git add data/spotlight.json
git add scripts/build_snapchat.py
git add scripts/build_spotlight.py
git add data/tiktok.json
git add assets/tiktok/
git add scripts/build_tiktok.py
git add update.sh

if git diff --cached --quiet; then
    echo "No changes."
else
    git commit -m "Update effect archive $(date +%Y-%m-%d)"
fi

git push origin main

echo "=== Notifying IndexNow ==="

python3 scripts/notify_indexnow.py   || echo "WARNING: IndexNow will retry next time."


echo "=== Update complete ==="
