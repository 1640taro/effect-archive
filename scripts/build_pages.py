import json
import re
import html
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://kintokido.com"
OUT = ROOT / "effects"

SOURCES = [
    ("effects.json", "youtube", "YouTube Shorts", "Watch on YouTube"),
    ("snapchat.json", "lens", "Snapchat Lens", "Try this Lens"),
    ("spotlight.json", "spotlight", "Snapchat Spotlight", "Watch on Snapchat"),
    ("tiktok.json", "tiktok", "TikTok", "Watch on TikTok"),
]

def esc(value):
    return html.escape(str(value or ""), quote=True)

items = []

for filename, folder, platform, action in SOURCES:
    data = json.loads(
        (ROOT / "data" / filename).read_text(encoding="utf-8")
    )

    for item in data:
        item = dict(item)
        vid = str(item["id"])

        if not re.fullmatch(r"[A-Za-z0-9_-]+", vid):
            continue

        item["path"] = f"/effects/{folder}/{vid}/"
        item["label"] = platform
        item["action"] = action

        thumb = item.get("thumbnail", "")
        if thumb.startswith("./"):
            thumb = BASE + "/" + thumb[2:]

        item["image"] = thumb

        title = item.get("title", "").strip()
        desc = item.get("description", "").strip()

        item["indexable"] = bool(
            title
            and not title.startswith("TikTok Video /")
            and len(desc) >= 60
        )

        items.append(item)

STYLE = """

/* KINTOKIDO SHOP */
.shop-promo {
    display: flex;
    align-items: center;
    gap: 24px;
    padding: 20px;
    margin: 24px 0;
    background: #1b1b1b;
    border: 1px solid #333;
    border-radius: 12px;
}
.shop-promo img {
    width: 240px;
    max-width: 35%;
    height: auto;
    border-radius: 8px;
}
.shop-copy { flex: 1; }
.shop-label {
    color: #a3e635;
    font-size: 11px;
    letter-spacing: 2px;
}
.shop-title {
    font-size: clamp(20px, 3vw, 30px);
    font-weight: 800;
    margin: 8px 0;
}
.shop-description {
    color: #aaa;
    font-size: 14px;
    line-height: 1.6;
}
.shop-link {
    display: inline-block;
    padding: 12px 18px;
    margin-top: 10px;
    background: #a3e635;
    color: #101010;
    font-size: 13px;
    font-weight: bold;
    border-radius: 6px;
    text-decoration: none;
}
.shop-link:hover { background: #bef264; }
.shop-meta {
    color: #999;
    font-size: 11px;
    margin-top: 10px;
}
@media (max-width: 600px) {
    .shop-promo {
        flex-direction: column;
        align-items: stretch;
        gap: 16px;
    }
    .shop-promo img {
        width: 100%;
        max-width: 100%;
    }
}

* { box-sizing: border-box; }
body {
    margin: 0;
    background: #101010;
    color: #f5f5f5;
    font-family: -apple-system, BlinkMacSystemFont, Arial, sans-serif;
}
main { max-width: 1000px; margin: auto; padding: 32px 24px; }
header, footer {
    color: #999;
    font-size: 12px;
    letter-spacing: 2px;
    padding: 20px 0;
}
header { border-bottom: 1px solid #333; }
footer { border-top: 1px solid #333; margin-top: 40px; }
a { color: #a3e635; text-decoration: none; }
h1 { font-size: clamp(30px, 5vw, 58px); line-height: 1.1; }
p { line-height: 1.7; }
.back { display: inline-block; margin: 24px 0; font-size: 13px; }
.label { color: #999; font-size: 12px; letter-spacing: 2px; }
.layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 32px;
    align-items: start;
}
.preview {
    width: 100%;
    max-height: 620px;
    object-fit: contain;
    background: #1b1b1b;
    border-radius: 12px;
}
.button {
    display: block;
    background: #a3e635;
    color: #101010;
    padding: 16px;
    text-align: center;
    font-weight: bold;
    border-radius: 8px;
    margin: 24px 0;
}
.tags { color: #a3e635; font-size: 13px; line-height: 2; }
.related {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
}
.related a { color: #f5f5f5; font-size: 13px; }
.related img {
    width: 100%;
    aspect-ratio: 4/5;
    object-fit: cover;
    background: #1b1b1b;
    border-radius: 8px;
}
@media(max-width: 650px) {
    .layout { grid-template-columns: 1fr; }
    .related { gap: 8px; }
}
"""

for i, item in enumerate(items):
    title = item.get("title") or "Interactive Effect"
    url = BASE + item["path"]

    desc = item.get("description", "").strip()
    if not desc:
        desc = (
            f"{title} — an interactive effect from "
            f"the D Kintokido archive on {item['label']}."
        )

    tags = " ".join(
        "#" + esc(t) for t in item.get("tags", [])
    )

    robots = (
        "index, follow, max-image-preview:large"
        if item["indexable"]
        else "noindex, follow"
    )

    related_items = [
        items[(i + offset) % len(items)]
        for offset in (1, 2, 3)
    ]

    related = "".join(
        f'<a href="{esc(r["path"])}">'
        f'<img src="{esc(r["image"])}" '
        f'alt="{esc(r["title"])}" loading="lazy">'
        f'<p>{esc(r["title"])}</p></a>'
        for r in related_items
    )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | D Kintokido</title>
<meta name="description" content="{esc(desc[:200])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc[:200])}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(item["image"])}">
<meta name="twitter:card" content="summary_large_image">
<style>{STYLE}</style>
<script src="/assets/analytics.js" defer></script>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-4677460047451450"
     crossorigin="anonymous"></script>
</head>
<body>
<main>
<header>D🧐 KINTOKIDO / INTERACTIVE EFFECT ARCHIVE</header>
<a class="back" href="/">← BACK TO ARCHIVE</a>
<div class="label">{esc(item["label"].upper())}</div>
<h1>{esc(title)}</h1>
<div class="layout">
<a href="{esc(item["url"])}" target="_blank" rel="noopener">
<img class="preview" src="{esc(item["image"])}" alt="{esc(title)}">
</a>
<div>
<p>{esc(desc)}</p>
<a class="button" href="{esc(item["url"])}"
target="_blank" rel="noopener">{esc(item["action"])} ↗</a>
<p class="tags">{tags}</p>
<p class="label">CREATED BY</p>
<p>D🧐 Kintokido</p>
</div>
</div>

<!-- KINTOKIDO SHOP START -->
<aside class="shop-promo" aria-label="Digital products">
    <img src="/assets/shop/ai-mini-game-prompt-pack-vol1.png"
         alt="AI Mini Game Prompt Pack Vol. 1"
         loading="lazy">
    <div class="shop-copy">
        <div class="shop-label">KINTOKIDO / CREATOR RESOURCES</div>
        <div class="shop-title">CREATE YOUR OWN.</div>
        <div class="shop-description">
            AI Mini Game Prompt Pack Vol. 1<br>
            10 customizable game prompts.<br>
            Create. Customize. Remix.
        </div>
        <a class="shop-link"
           href="https://kintokido.gumroad.com/l/ai-mini-game-prompt-pack-vol1?utm_source=effect_archive&amp;utm_medium=website&amp;utm_campaign=prompt_pack_vol1&amp;utm_content=effect_detail"
           target="_blank" rel="noopener sponsored">
            GET THE PROMPT PACK — $12 USD ↗
        </a>
        <div class="shop-meta">
            Digital download · Commercial use license included
        </div>
    </div>
</aside>
<!-- KINTOKIDO SHOP END -->

<h2>Explore more effects</h2>
<div class="related">{related}</div>
<footer>THIS EFFECT MADE FOR YOU. &nbsp; / &nbsp; <a href="/privacy.html">Privacy</a></footer>
</main>
</body>
</html>
"""

    dest = ROOT / item["path"].lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)

    if not dest.exists() or dest.read_text(encoding="utf-8") != page:
        dest.write_text(page, encoding="utf-8")


# Remove obsolete generated pages.
expected = {
    ROOT / item["path"].lstrip("/") / "index.html"
    for item in items
}

removed = 0

if not items:
    raise SystemExit("ERROR: Empty archive.")

for folder in ("youtube", "lens", "spotlight", "tiktok"):
    for page in (OUT / folder).glob("*/index.html"):
        if page not in expected:
            page.unlink()
            removed += 1
            if not any(page.parent.iterdir()):
                page.parent.rmdir()

print("Removed obsolete pages:", removed)

ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", ns)
sitemap = ET.Element(f"{{{ns}}}urlset")

urls = [BASE + "/"] + [
    BASE + item["path"]
    for item in items if item["indexable"]
]

for url in urls:
    entry = ET.SubElement(sitemap, f"{{{ns}}}url")
    ET.SubElement(entry, f"{{{ns}}}loc").text = url

ET.ElementTree(sitemap).write(
    ROOT / "sitemap.xml",
    encoding="utf-8",
    xml_declaration=True
)

print("Generated pages:", len(items))
print("Indexable effect pages:", len(urls) - 1)
print("Sitemap URLs:", len(urls))
