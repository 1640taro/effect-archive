#!/bin/bash

set -e

cd "$(dirname "$0")"

WORK="$HOME/Projects/effect-archive-work"
YTDLP="$HOME/.local/bin/yt-dlp"

mkdir -p "$WORK"

echo "=== Fetching YouTube Shorts ==="

"$YTDLP" \
    --flat-playlist \
    --skip-download \
    --dump-single-json \
    "https://www.youtube.com/@chantaro860/shorts/" \
    > "$WORK/youtube-raw.tmp.json"

python3 -m json.tool \
    "$WORK/youtube-raw.tmp.json" > /dev/null

mv "$WORK/youtube-raw.tmp.json" \
   "$WORK/youtube-raw.json"

echo "=== Building archive ==="

python3 scripts/build_archive.py

echo "=== Publishing ==="

git add data/effects.json

if git diff --cached --quiet; then
    echo "No changes."
else
    git commit -m "Update effect archive $(date +%Y-%m-%d)"
fi

git push origin main

echo "=== Update complete ==="
