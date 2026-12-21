"""Restore task-specific links after the legacy page renderers run."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ROUTES = {
    "": [
        ("My iPhone video looks dark in VLC", "iphone-hdr-video-too-dark-vlc-sdr-copy"),
        ("My voice memo is too big to send", "send-long-voice-memo-iphone"),
        ("I need a smaller PDF I can still read", "compress-scanned-pdf-readable"),
        ("I want four photos on one 4 × 6 print", "put-four-photos-on-one-4x6-print-iphone"),
        ("My printer asks for 300 DPI", "change-72-to-300-dpi"),
        ("I want to send a Live Photo to Android", "share-live-photo-motion-android-video"),
    ],
    "compress-audio": [
        ("Send a long iPhone voice memo", "send-long-voice-memo-iphone"),
        ("Estimate file size from bitrate", "audio-bitrate-file-size"),
        ("Send a smaller recording on WhatsApp", "compress-audio-for-whatsapp"),
    ],
    "compress-video": [
        ("Fit a video under your Discord upload limit", "compress-video-for-discord"),
        ("Compare H.264 and HEVC file sizes", "h264-to-hevc-smaller-copy"),
        ("Fit an iPhone video into a Gmail attachment", "fit-iphone-video-personal-gmail-attachment"),
        ("Keep the original when making a smaller video", "make-iphone-video-smaller-without-zip"),
        ("Check color and codec before converting", "hdr-vs-hevc-vs-mp4"),
    ],
    "pdf-to-jpg": [
        ("Save PDF pages as JPG images on iPhone", "pdf-pages-to-jpg-iphone"),
    ],
    "watermark-pdf": [
        ("Keep small text readable under a DRAFT watermark", "draft-watermark-pdf-readable"),
        ("Why a watermark leaves private text visible", "pdf-watermark-not-redaction"),
    ],
    "mov-to-mp4": [
        ("Choose a compatible codec for an iPhone HEVC video", "hevc-to-mp4-iphone"),
        ("Why an MP4 can still contain HDR video", "hdr-vs-hevc-vs-mp4"),
    ],
    "compress-pdf": [
        ("Compress a scan without losing fine print", "compress-scanned-pdf-readable"),
        ("Prepare a receipt for SAP Concur", "compress-pdf-receipt-sap-concur-iphone"),
        ("Combine several scanned pages into one PDF", "scan-several-paper-pages-one-pdf-iphone"),
    ],
    "mp3-to-m4a": [
        ("Compare AAC and MP3 before converting", "aac-vs-mp3"),
    ],
    "trim-audio": [
        ("Keep a WAV master and share a smaller MP3 copy", "wav-to-mp3-editing-copy"),
    ],
    "combine-photos": [
        ("Keep faces inside the collage frame", "photo-collage-crop-faces"),
        ("Check the crop from a 4 × 6 layout to a 5 × 7 print", "5x7-photo-crop-ratio"),
        ("Fit four photos on a 4 × 6 print", "put-four-photos-on-one-4x6-print-iphone"),
        ("Check 4 × 6 pixels at 300 DPI", "4x6-photo-pixels-300-dpi"),
        ("Turn receipt screenshots into one upload", "combine-receipt-screenshots-one-upload-iphone"),
    ],
    "hdr-video-checker": [
        ("Why does my iPhone video look dark in VLC?", "iphone-hdr-video-too-dark-vlc-sdr-copy"),
        ("Convert an HDR video to SDR on iPhone", "hdr-to-sdr-iphone"),
        ("Tell HDR, HEVC and MP4 apart", "hdr-vs-hevc-vs-mp4"),
    ],
}

HOME_APPS = {
    "iphone-hdr-video-too-dark-vlc-sdr-copy": ("videofix", "Check HDR and export SDR with VideoFix"),
    "send-long-voice-memo-iphone": ("audio-compressor", "Shrink a voice memo with Audio Compressor"),
    "compress-scanned-pdf-readable": ("pdf-compressor", "Check a scan with PDF Compressor"),
    "put-four-photos-on-one-4x6-print-iphone": ("collage-maker", "Lay out a grid with Combine Photos"),
    "change-72-to-300-dpi": ("dpi", "Check print size with DPI"),
    "share-live-photo-motion-android-video": ("livephoto", "Keep sound with Live Photo to Video"),
}


def apply():
    for slug, links in ROUTES.items():
        page = ROOT / slug / "index.html"
        content = page.read_text()
        items = []
        for label, route in links:
            if not (ROOT / "guides" / route / "index.html").is_file():
                raise FileNotFoundError(route)
            article = f'<a href="/guides/{route}/">{escape(label)}<span aria-hidden="true">→</span></a>'
            if slug:
                items.append(article)
                continue
            product, task = HOME_APPS[route]
            if not (ROOT / 'apps' / product / 'index.html').is_file():
                raise FileNotFoundError(product)
            items.append(f'<div class="task-choice">{article}'
                         f'<a href="/apps/{product}/">{escape(task)}</a></div>')
        title = "What are you trying to do?" if not slug else "Related guides"
        block = (f'<section class="task-routes" data-task-links=""><h2>{title}</h2>'
                 f'<div>{"".join(items)}</div></section>')
        content = re.sub(r'<section [^>]*data-task-links[^>]*>.*?</section>', '', content, flags=re.S)
        if '/assets/task-links.css' not in content:
            content = content.replace('</head>', '<link href="/assets/task-links.css" rel="stylesheet"/></head>', 1)
        if not slug:
            content = content.replace('>Easy Background Remover</a>', '>White Background Photo Cutout</a>')
            content = content.replace('>Video guides →</a>', '>All guides →</a>')
        # Keep links outside the tool's download panel.
        anchor = '<aside class="visual-app"' if slug in {'pdf-to-jpg', 'trim-audio'} else '<aside'
        if anchor not in content:
            raise ValueError(f"No insertion point in {slug}")
        content = content.replace(anchor, block + anchor, 1)
        page.write_text(content)
    from task_routes import apply as add_links
    add_links()

if __name__ == "__main__":
    apply()
