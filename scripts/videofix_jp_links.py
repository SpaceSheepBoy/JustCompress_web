"""Refresh the Japanese VideoFix card and product page from reviewed local data."""
from copy import deepcopy
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup
from article_i18n import SITE, digest, load, route, validate

ROOT = Path(__file__).resolve().parents[1]
APP_ID = '6812821310'


def reviewed(root):
    locale = root/'locales'
    text = load(locale/'ja.json')
    review = load(locale/'review.json')
    app = next(a for a in load(root/'scripts/app-portfolio.json')['apps'] if a['id']==APP_ID)
    facts = {k:app[k] for k in ('benefit','features','access','caveat')}
    if (digest(load(locale/'en.json')) != review['source_sha256']
            or digest(text) != review['catalogs']['ja']
            or digest(facts) != load(locale/'source-baseline.json')['videofix']):
        raise ValueError('Recheck the Japanese VideoFix product translation')
    guides = []
    for entry, page, _ in validate(root):
        if entry.get('adapter') != 'videofix' or 'ja' not in entry['locales']:
            continue
        url = route(page, 'ja')
        body = load(locale/'articles'/entry['id']/'ja.json')
        if not (root/url.strip('/')/'index.html').is_file():
            raise ValueError('Build the translated guide first: '+url)
        guides.append((url, body['title'], body['ui.tag']))
    if not guides or len({g[2] for g in guides}) != 1:
        raise ValueError('Expected reviewed Japanese VideoFix guides')
    return text, guides


def display_source(root, screen):
    path = root/screen['src'].lstrip('/')
    if hashlib.sha256(path.read_bytes()).hexdigest() != screen['sha256']:
        raise ValueError('Unexpected Japanese screenshot: '+str(path))
    if path.stat().st_size <= 1_000_000:
        return screen['src']
    web = path.with_name(path.stem+'-web-'+screen['sha256'][:12]+'.webp')
    if not web.is_file() or web.stat().st_size > 1_000_000:
        raise ValueError('Run the image optimizer on the new screenshot: '+str(path))
    return '/'+web.relative_to(root).as_posix()


def apply(root=ROOT):
    copy, guides = reviewed(root)
    store = load(root/'locales/store-snapshots.json')['videofix']['ja']
    mac = next(a for a in load(root/'scripts/mac-downloads.json')['apps'] if a['id']==APP_ID)
    urls = [display_source(root, screen) for screen in store['screens']]
    checked = datetime.fromisoformat(store['checked_at']).astimezone(ZoneInfo('Europe/Paris')).date()
    updates = {}
    for product, route_path in [(False,'/apps/ja/'), (True,'/apps/videofix/ja/')]:
        path = root/route_path.strip('/')/'index.html'
        raw = path.read_text()
        soup = BeautifulSoup(raw, 'html.parser')
        scope = soup.main if product else soup.select_one('#name-'+APP_ID).find_parent('article')
        if (soup.html['lang'] != 'ja' or scope.find('h1' if product else 'h2').get_text() != store['trackName']
                or scope.select_one('a.localized-store-badge')['href'] != store['trackViewUrl']):
            raise ValueError('Unexpected Japanese product or store identity on '+route_path)
        for old in scope.select('[data-videofix-guides]'):
            old.decompose()
        nav = soup.new_tag('nav',attrs={'data-videofix-guides':'','aria-label':guides[0][2]})
        heading = soup.new_tag('h2' if product else 'h3')
        heading.string = guides[0][2]
        nav.append(heading)
        items = soup.new_tag('ul')
        for href, label, _ in guides:
            li = soup.new_tag('li')
            link = soup.new_tag('a',href=href,hreflang='ja')
            link.string = label
            li.append(link)
            items.append(li)
        nav.append(items)
        images = scope.select('.store-shots img' if product else '.catalog-shots img')
        if len(images) != len(urls):
            raise ValueError('Unexpected screenshot count')
        for image, src, record in zip(images, urls, store['screens']):
            image['src'] = src
            image['width'],image['height'] = str(record['width']),str(record['height'])
            if image.parent.name == 'a' and image.parent.get('href','').startswith('/assets/'):
                image.parent['href'] = src
        if product:
            nav['class'] = 'product-section'
            scope.select_one('header.product-heading').insert_after(nav)
            scope.select_one('.product-version').string = (
                f"{copy['common.version']} {store['version']} · iOS {store['minimumOsVersion']} · "
                f"{copy['common.checked']} {checked.isoformat()}")
            for script in soup.select('script[type="application/ld+json"]'):
                data = json.loads(script.string)
                if data.get('@type') == 'SoftwareApplication':
                    data.update(softwareVersion=store['version'], operatingSystem='iOS '+store['minimumOsVersion'],
                                screenshot=[SITE+src for src in urls])
                    raw = raw.replace(script.string,json.dumps(data,ensure_ascii=False).replace('</','<\\/'))
            action = scope.select_one('.product-download a[href*="apps.apple.com"]')
            action['class'] = 'product-store-badge'
            action['style'] = 'display:inline-flex;padding:10px;background:transparent'
            action.clear()
            action.append(deepcopy(scope.select_one('header .official-app-store-badge')))
        else:
            scope.select_one('a.mac-download-badge')['href'] = mac['localized_urls']['ja']
            scope.append(nav)
        if product:
            start = raw.index('<main>')
            end = raw.index('</main>',start)+len('</main>')
            updated = raw[:start]+str(scope)+raw[end:]
        else:
            updated = str(soup)
        if updated != raw:
            updates[path] = updated
    sitemap = root/'scripts/page-inventory.xml'
    xml = sitemap.read_text()
    for path in updates:
        url = SITE+'/'+path.parent.relative_to(root).as_posix()+'/'
        pattern = r'(<loc>'+re.escape(url)+r'</loc>\s*<lastmod>)[^<]+'
        xml, count = re.subn(pattern,lambda m:m.group(1)+checked.isoformat(),xml)
        if count != 1:
            raise ValueError('Missing canonical sitemap entry for '+url)
    if xml != sitemap.read_text():
        updates[sitemap] = xml
    for path, body in updates.items():
        path.write_text(body)
    return list(updates)


if __name__ == '__main__':
    print('Updated Japanese VideoFix routes:',len(apply()))

if __name__ == '__main__':
    from google_focus import finalize
    finalize()
