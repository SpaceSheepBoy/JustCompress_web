"""Final website build step. Keep the public sitemap separate from the page inventory."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET

from bs4 import BeautifulSoup
from seo_metadata import META_TAG

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://justcompress.online/'
INVENTORY = 'scripts/page-inventory.xml'
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('', NS)
TAG = b'<meta name="googlebot" content="noindex">'
CLOSE = re.compile(br'</head\s*>', re.I)


def strip_focus(data):
    """Strip only the Google directive owned by this trial, including serialized forms."""
    def clean(match):
        if 'googlebot' not in match.group().lower():
            return match.group()
        node = BeautifulSoup(match.group(), 'html.parser').meta
        if (node.get('name', '').lower() == 'googlebot'
                and node.get('content', '').strip().lower() == 'noindex'):
            return ''
        return match.group()
    if b'googlebot' not in data.lower():
        return data
    head = CLOSE.search(data)
    if not head:
        return data
    return META_TAG.sub(clean, data[:head.start()].decode()).encode() + data[head.start():]


def git_pages(root, revision, paths):
    '''Read committed HTML in one batch. Missing files are new or deleted.'''
    names = list(paths)
    if not names:
        return {}
    queries = ''.join(f'{revision}:{name}\n' for name in names).encode()
    data = subprocess.check_output(['git', 'cat-file', '--batch'], input=queries, cwd=root)
    result = {}
    offset = 0
    for name in names:
        end = data.index(b'\n', offset)
        header = data[offset:end]
        offset = end + 1
        if not header.endswith(b' missing'):
            size = int(header.split()[-1])
            result[name] = data[offset:offset+size]
            offset += size + 1
    return result


def inspect(data):
    head = CLOSE.search(data)
    if not head:
        raise ValueError('Missing closing head tag')
    html = data[:head.end()].decode()
    for raw in META_TAG.findall(html):
        if not re.search('robots|googlebot|refresh', raw, re.I):
            continue
        tag = BeautifulSoup(raw, 'html.parser').meta
        name = tag.get('name', '').lower()
        if tag.get('http-equiv', '').lower() == 'refresh':
            return 'redirect'
        if name in ('robots', 'googlebot') and re.search(r'\b(noindex|none)\b', tag.get('content', ''), re.I):
            if name == 'googlebot':
                raise ValueError('Conflicting Google directive')
            return 'preexisting_noindex'
    if b'data-site-redirect' in data:
        return 'redirect'
    return 'eligible'


def pages(root):
    for path in sorted(root.rglob('index.html')):
        rel = path.relative_to(root)
        if any(x.startswith('.') or x in {'scripts', 'vendor', 'node_modules'} for x in rel.parts):
            continue
        yield SITE + rel.as_posix()[:-len('index.html')], path


def xml(nodes):
    tree = ET.Element('{' + NS + '}urlset')
    tree.extend(nodes)
    ET.indent(tree, space='  ')
    return ET.tostring(tree, encoding='utf-8', xml_declaration=True) + b'\n'


def apply(root=ROOT, check=False, changed=None):
    policy = json.loads((root / 'scripts/google-focus.json').read_text())
    core = set(policy['core'])
    if len(core) != 35 or len(policy['core']) != 35:
        raise ValueError('Expected exactly 35 unique URLs')
    inventory = root / INVENTORY
    old = {node.findtext('{*}loc'): node for node in ET.parse(inventory).getroot()}
    updates, listed, excluded = {}, {}, {}
    for url, path in pages(root):
        raw = path.read_bytes()
        clean = strip_focus(raw)
        category = inspect(clean)
        if category != 'eligible':
            excluded[url] = category
            continue
        expected = clean
        if policy['enabled'] and url not in core:
            expected = CLOSE.sub(lambda m: TAG + m.group(), clean, count=1)
        if raw != expected:
            updates[path] = expected
        if changed is not None and path in changed:
            node = old.setdefault(url, ET.Element('{' + NS + '}url'))
            if node.find('{*}loc') is None:
                ET.SubElement(node, '{' + NS + '}loc').text = url
            stamp = node.find('{*}lastmod')
            if stamp is None:
                stamp = ET.SubElement(node, '{' + NS + '}lastmod')
            stamp.text = date.today().isoformat()
        if url in old:
            listed[url] = old[url]
        else:
            node = ET.Element('{' + NS + '}url')
            ET.SubElement(node, '{' + NS + '}loc').text = url
            listed[url] = node
    if core - listed.keys():
        raise ValueError(f'Missing or excluded core pages: {core - listed.keys()}')
    if excluded != policy['excluded']:
        raise ValueError('Unexpected robots exclusions or redirects. Review before publishing.')
    public = core if policy['enabled'] else set(listed)
    for target, urls in [(inventory, listed), (root / 'sitemap.xml', public)]:
        expected = xml([listed[u] for u in sorted(urls)])
        if target.read_bytes() != expected:
            updates[target] = expected
    if check and updates:
        raise ValueError(f'{len(updates)} stale outputs. First: {next(iter(updates))}')
    for target, content in updates.items():
        target.write_bytes(content)
    return dict(all_pages=len(listed), public=len(public), google_only=len(listed)-len(public),
                excluded=len(excluded), updated=len(updates))


def finalize(changed=None):
    result = apply(changed=changed)
    apply(check=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    print(json.dumps(apply(check=True) if args.check else finalize()))
