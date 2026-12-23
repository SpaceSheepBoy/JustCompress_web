"""Link independent answers from the home page, products and related articles."""

from pathlib import Path
from html import escape
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://justcompress.online/"
GROUPS = [
    (
        "Video exports",
        [
            ("videofix", "iPhone still saves MOV"),
            ("just-captions", "Two subtitle tracks on YouTube"),
            ("livephoto", "Save a frame before a blink"),
        ],
    ),
    (
        "Audio and recording",
        [
            ("audio-compressor", "A form rejects an MP3"),
            ("audio-sync", "Drums drift out of sync"),
            ("camrecorder", "Mac recording loses sound"),
        ],
    ),
    (
        "Photos and prints",
        [
            ("photofix", "Open HEIC photos on Windows"),
            ("dpi", "Print a 4 × 6 photo at 8 × 10"),
            ("cutout", "A transparent PNG turns white"),
        ],
    ),
    (
        "Document fixes",
        [
            ("pdf-compressor", "Scans sort as 1, 10, 2"),
            ("pdf-watermarker", "Two names on a watermarked PDF"),
            ("collage-maker", "Screenshots in reverse order"),
        ],
    ),
    (
        "Camera and library",
        [
            ("retrophone", "Compare four retro filters"),
            ("glowpop", "Compare two foundation shades"),
            ("vidkit", "Missing duplicate videos"),
        ],
    ),
    (
        "Daily routines and games",
        [
            ("dying-soon", "Block scrolling during audiobooks"),
            ("sober-wins", "Count days across short streaks"),
            ("hop-town", "Fill a fridge with earned coins"),
        ],
    ),
]


MORE_GUIDES = [
    (
        "Video colour and playback",
        [
            ("apple-log-to-rec709-iphone", "Turn flat Apple Log footage into Rec. 709"),
            ("hdr-vs-sdr-video", "Compare HDR and SDR playback"),
            ("hdr-vs-hevc-vs-mp4", "Tell HDR, HEVC and MP4 apart"),
            ("technical-vs-creative-luts", "Choose a conversion or a creative LUT"),
            ("rec-709-vs-rec-2020", "Choose Rec. 709 or Rec. 2020"),
            ("hlg-vs-pq-hdr-video", "Identify HLG or PQ video"),
            ("hdr-to-sdr-iphone", "Convert iPhone HDR video to SDR"),
            ("iphone-dolby-vision-shows-as-hlg", "Why Dolby Vision plays as HLG"),
            ("hdr-tone-mapping-highlights", "Keep detail in bright highlights"),
        ],
    ),
    (
        "Smaller videos and subtitles",
        [
            ("batch-resize-videos-iphone", "Resize several videos at once"),
            ("compress-video-iphone", "Make an iPhone video smaller"),
            ("change-video-frame-rate-iphone", "Change a clip’s frame rate"),
            ("compress-video-for-discord", "Fit a video under a Discord upload limit"),
            ("make-video-gif-smaller-iphone", "Shrink a GIF made from a video"),
            ("h264-to-hevc-smaller-copy", "Save a smaller HEVC copy"),
            ("export-srt-subtitles-iphone", "Export a separate SRT file"),
            ("burn-captions-into-video-iphone", "Make captions part of the picture"),
        ],
    ),
    (
        "Audio and music",
        [
            ("audio-bitrate-file-size", "Estimate file size from audio bitrate"),
            ("compress-audio-for-whatsapp", "Shrink audio for WhatsApp"),
            ("aac-vs-mp3", "Choose AAC or MP3 for sharing"),
            ("pitch-vs-tempo-music-practice", "Slow a song without changing pitch"),
            ("wav-to-mp3-editing-copy", "Make an MP3 and keep the WAV master"),
            ("mp3-to-wav-compatible-copy", "Convert MP3 to a WAV editing copy"),
            ("export-voice-memos-without-silence-iphone", "Export a voice memo with shorter pauses"),
        ],
    ),
    (
        "Printing and collages",
        [
            ("4x6-photo-pixels-300-dpi", "Check pixel dimensions for a 4 × 6 print"),
            ("5x7-photo-crop-ratio", "Preview the crop for a 5 × 7 print"),
            ("combine-photos-iphone", "Combine photos on iPhone"),
            ("why-photo-collage-looks-blurry", "Find what makes a collage blurry"),
            ("photo-collage-crop-faces", "Keep faces inside the collage frame"),
        ],
    ),
    (
        "Photos and selfies",
        [
            ("hdr-photos-to-sdr-iphone", "Share an SDR copy of an HDR photo"),
            ("convert-raw-to-jpeg-iphone", "Convert RAW to JPEG"),
            ("remove-photo-location-export", "Check location data before sharing"),
            ("screen-fill-light-selfies", "Use the screen as a selfie light"),
            ("turn-video-into-live-photo-iphone", "Turn a video into a Live Photo"),
            ("selfie-glasses-screen-reflections", "Reduce screen glare on glasses"),
        ],
    ),
    (
        "Documents and focus",
        [
            ("pdf-pages-to-jpg-iphone", "Save PDF pages as JPEGs"),
            ("draft-watermark-pdf-readable", "Keep text legible under a draft stamp"),
            ("pdf-watermark-not-redaction", "Check what a watermark leaves visible"),
            ("block-apps-study-session", "Block distractions for a study session"),
            ("block-apps-at-bedtime-iphone", "Set an app limit for bedtime"),
        ],
    ),
]


def more_guides():
    blocks = []
    for topic, pages in MORE_GUIDES:
        links = []
        for slug, label in pages:
            if not (ROOT / "guides" / slug / "index.html").is_file():
                raise ValueError(f"Missing guide: {slug}")
            links.append(f'<li><a href="/guides/{slug}/">{escape(label)}</a></li>')
        blocks.append(
            f"<details><summary>{escape(topic)}</summary><ul>{''.join(links)}</ul></details>"
        )
    return (
        '<h3>More how-to guides</h3><div class="more-guides">'
        + "".join(blocks)
        + "</div>"
    )


def apply():
    articles = json.loads((ROOT / "scripts/seo-content.json").read_text())
    tasks = {p["taskGuide"]["app"]: p for p in articles if p.get("taskGuide")}
    if not tasks:
        return
    dates = {}

    def change(url, content, date):
        file = ROOT / url.strip("/") / "index.html"
        if file.read_text() != content:
            file.write_text(content)
        dates[BASE + url.lstrip("/")] = date

    groups = []
    for title, items in GROUPS:
        links = []
        for slug, label in items:
            if slug in tasks:
                links.append(
                    f'<li><a href="/{tasks[slug]["slug"]}/">{escape(label)}</a></li>'
                )
        if links:
            groups.append(
                f"<div><h3>{escape(title)}</h3><ul>{''.join(links)}</ul></div>"
            )
    home = (ROOT / "index.html").read_text()
    home = re.sub(
        r"<section [^>]*data-task-shelf[^>]*>.*?</section>", "", home, flags=re.S
    )
    shelf = (
        '<section data-task-shelf=""><h2>Find a fix</h2><div>'
        + "".join(groups)
        + "</div>"
        + more_guides()
        + "</section>"
    )
    if "/assets/task-shelf.css" not in home:
        home = home.replace(
            "</head>", '<link rel="stylesheet" href="/assets/task-shelf.css"/></head>'
        )
    if "<footer" not in home:
        raise ValueError("Missing home page footer")
    change(
        "/",
        home.replace("<footer", shelf + "<footer", 1),
        max(p["published"] for p in tasks.values()),
    )
    lines = []
    for slug, p in tasks.items():
        href = "/" + p["slug"] + "/"
        label = escape(p["i18n"]["ui"]["searchTitle"])
        lines.append(f"- [{p['title']}]({BASE}{p['slug']}/): {p['description']}")
        product = f"/apps/{slug}/"
        targets = [product]
        related = next(
            (
                x["url"]
                for x in p["related"]
                if "/guides/" in x["url"] or x["url"].startswith("/tutorials/")
            ),
            None,
        )
        if related:
            targets.append(related)
        for url in targets:
            html = (ROOT / url.strip("/") / "index.html").read_text()
            marker = "data-read-" + slug
            html = re.sub("<p [^>]*" + marker + "[^>]*>.*?</p>", "", html, flags=re.S)
            link = f'<p {marker}=""><a href="{href}">{label} →</a></p>'
            if url == product:
                html, count = re.subn(
                    r'(<section [^>]*id="walkthrough"[^>]*>.*?</h2>)',
                    lambda m: m[1] + link,
                    html,
                    flags=re.S,
                )
                if count != 1:
                    raise ValueError("Missing task on " + url)
            else:
                end = "</article>" if "</article>" in html else "</main>"
                if end not in html:
                    raise ValueError("Missing guide body on " + url)
                html = html.replace(end, link + end, 1)
            change(url, html, p["published"])
    llms = ROOT / "llms.txt"
    copy = re.sub(
        r"## Troubleshooting by task\n.*?(?=## |\Z)", "", llms.read_text(), flags=re.S
    )
    heading = "## Apps\n"
    if heading not in copy:
        raise ValueError("Missing app list")
    llms.write_text(
        copy.replace(
            heading,
            "## Troubleshooting by task\n\n" + "\n".join(lines) + "\n\n" + heading,
            1,
        )
    )
    site = ROOT / "scripts/page-inventory.xml"

    def stamp(match):
        tag = match[0]
        url = re.search("<loc>([^<]+)</loc>", tag)[1]
        if url in dates:
            tag = re.sub(
                "<lastmod>([^<]+)</lastmod>",
                lambda m: "<lastmod>" + max(m[1], dates[url]) + "</lastmod>",
                tag,
            )
        return tag

    xml = re.sub(r"<url>.*?</url>", stamp, site.read_text(), flags=re.S)
    ET.fromstring(xml)
    site.write_text(xml)


if __name__ == "__main__":
    apply()

if __name__ == '__main__':
    from google_focus import finalize
    finalize()
