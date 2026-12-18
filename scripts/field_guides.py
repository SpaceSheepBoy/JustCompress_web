"""Publish task instructions on the existing product and directory pages."""

from html import escape
import json
from pathlib import Path
from urllib.parse import urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
CSS = "/assets/field-guides.css"
JS = "/assets/task-checks.js"
CALCULATORS = {
    "dpi": (
        "Will my photo fit the paper?",
        "Use the dimensions of your original. The long edges align automatically. The estimate assumes a borderless crop before any extra trimming by the printer.",
        [
            ("Width in pixels", 4032, 1, 200000, 1),
            ("Height in pixels", 3024, 1, 200000, 1),
            ("Paper width in inches", 6, 0.1, 200, 0.01),
            ("Paper height in inches", 4, 0.1, 200, 0.01),
        ],
    ),
    "audio-sync": (
        "Will one shift fix both cues?",
        "Measure the sound relative to the picture at each cue. Enter a positive number for late sound and a negative number for early sound. One second is 1,000 ms.",
        [
            ("First cue in ms", 80, -60000, 60000, 0.01),
            ("Last cue in ms", 200, -60000, 60000, 0.01),
        ],
    ),
    "pdf-compressor": (
        "Will the merged file fit the upload limit?",
        "Use the size of the saved PDF. One MB here is 1,000,000 bytes. Check whether the limit applies to one document or the whole submission.",
        [
            ("PDF size in MB", 8, 0.001, 100000, 0.001),
            ("Upload limit in MB", 5, 0.001, 100000, 0.001),
        ],
    ),
}


def calculator(slug):
    if slug not in CALCULATORS:
        return ""
    title, explanation, fields = CALCULATORS[slug]
    inputs = "".join(
        f'<label>{label}<input type="number" value="{value}" min="{low}" max="{high}" step="{step}" required/></label>'
        for label, value, low, high, step in fields
    )
    return (
        f'<div hidden data-calculator="{slug}"><h3>{title}</h3><p>{explanation}</p>'
        f'<div class="measure-fields">{inputs}</div><output aria-live="polite"></output></div>'
    )


def instructions(row, app, store):
    steps = "".join(f"<li>{escape(text)}</li>" for text in row["steps"])
    references = {
        "vidkit": ("102260", "How Photos finds duplicate images and videos"),
        "photofix": ("116944", "HEIF photos and transfer settings"),
        "videofix": ("116944", "Camera formats and the Most Compatible setting"),
    }
    source = ""
    if row["slug"] in references:
        number, label = references[row["slug"]]
        source = f'<p><a href="https://support.apple.com/en-us/{number}">Apple Support · {label}</a></p>'
    return f"""<section class="field-guide" id="walkthrough" aria-labelledby="walkthrough-title">
<h2 id="walkthrough-title">{escape(row["question"])}</h2>
<p>{escape(row["answer"])}</p>
<ol>{steps}</ol>
<p class="verify-result"><strong>Check the result</strong> · {escape(row["check"])}</p>
<p class="guide-limit">{escape(row["limit"])}</p>
{calculator(row["slug"])}{source}
<a href="{escape(store)}">{escape(app["name"])} on the App Store</a></section>"""


def parse(markup):
    return BeautifulSoup(markup, "html.parser")


def page(path):
    soup = parse(path.read_text())
    for item in soup.select(f'.field-guide,.field-jump,script[src="{JS}"]'):
        item.decompose()
    if not soup.select_one(f'link[href="{CSS}"]'):
        soup.head.append(soup.new_tag("link", href=CSS, rel="stylesheet"))
    return soup


def apply():
    scripts = ROOT / "scripts"
    apps = {
        a["slug"]: a for a in json.loads((scripts / "product-answers.json").read_text())
    }
    rows = json.loads((scripts / "field-guides.json").read_text())
    directory = ROOT / "apps/index.html"
    catalog = page(directory)
    rendered = {}
    for row in rows:
        slug = row["slug"]
        app = apps[slug]
        target = ROOT / "apps" / slug / "index.html"
        product = page(target)
        anchor = product.select_one(
            "main > #screenshots, main > .store-figure, main > .examples"
        )
        store = next(
            a["href"]
            for a in product.select("main a[href]")
            if urlsplit(a["href"]).netloc == "apps.apple.com"
            and ("id" + app["id"]) in urlsplit(a["href"]).path.split("/")
        )
        if target in rendered or not anchor or len(row["steps"]) != 3:
            raise ValueError(f"Check the instructions or gallery for {slug}")
        anchor.insert_after(parse(instructions(row, app, store)))
        if slug in CALCULATORS:
            product.body.append(product.new_tag("script", src=JS, defer=""))
        rendered[target] = str(product)
        task = catalog.select_one(f"article#{slug} .app-task")
        task.insert_after(
            parse(
                f'<p class="field-jump"><a href="/apps/{slug}/#walkthrough">{escape(row["question"])}</a></p>'
            )
        )
    rendered[directory] = str(catalog)
    for path, html in rendered.items():
        if path.read_text() != html:
            path.write_text(html)
    from task_routes import apply as add_links

    add_links()


if __name__ == "__main__":
    apply()
