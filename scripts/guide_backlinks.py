"""Keep one reading list per destination, including when a guide is rebuilt."""
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
# Only replace lists owned by this generator. Leave editorial recommendations alone.
BLOCK = re.compile(
    r'<section data-(?:structured-article-backlink-[\w-]+|guide-reading-list)(?:="")?>'
    r'<h2>Related practical guides</h2><ul>.*?</ul></section>', re.S
)


def destinations():
    grouped = defaultdict(list)
    for page in json.loads((ROOT / "scripts/seo-content.json").read_text()):
        if page.get("published") and page.get("discoveryBacklink"):
            grouped[page["discoveryBacklink"]].append(page)
    return grouped


def render(html, pages):
    if not pages:
        return html
    if html.count("</main>") != 1:
        raise ValueError("Expected one main element")
    items = {}
    for page in pages:
        key = page["i18n"]["id"]
        if not re.fullmatch(r"[\w-]+", key):
            raise ValueError(key)
        href = "/" + page["slug"] + "/"
        items[href] = (f'<li data-structured-article-backlink-{key}="">'
                       f'<a href="{escape(href)}">{escape(page["title"])}</a></li>')
    block = ('<section data-guide-reading-list=""><h2>Related practical guides</h2>'
             f'<ul>{"".join(items.values())}</ul></section>')
    return BLOCK.sub("", html).replace("</main>", block + "</main>", 1)


def apply(paths):
    groups = destinations()
    for name in sorted(set(paths) & groups.keys()):
        dest = ROOT / name
        source = dest.read_text()
        result = render(source, groups[name])
        if result != source:
            dest.write_text(result)


if __name__ == "__main__":
    apply(sys.argv[1:])
