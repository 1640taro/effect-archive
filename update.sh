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

echo "=== Publishing ==="

git add data/effects.json
git add data/snapchat.json
git add data/spotlight.json
git add scripts/build_snapchat.py
git add scripts/build_spotlight.py
git add update.sh

if git diff --cached --quiet; then
    echo "No changes."
else
    git commit -m "Update effect archive $(date +%Y-%m-%d)"
fi

git push origin main

echo "=== Update complete ==="
