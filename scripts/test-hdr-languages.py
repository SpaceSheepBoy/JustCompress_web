"""Check the published markup and a fresh render of both VideoFix guides."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from bs4 import BeautifulSoup
from videofix_guides import render

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://justcompress.online'
guides = {g['slug']: g for g in json.loads((ROOT / 'scripts/tutorial-guides.json').read_text())
          if g.get('videofix_case')}
urls = {n.text for n in ElementTree.parse(ROOT / 'scripts/page-inventory.xml').iterfind('.//{*}loc')}


def check(html, route, lang, tutorial):
    soup = BeautifulSoup(html, 'html.parser')
    paths = {'en': route, 'ja': route + 'ja/', 'x-default': route}
    url = SITE + paths[lang]
    assert url in urls and soup.html['lang'] == lang, url
    assert soup.select_one('link[rel=canonical]')['href'] == url
    assert {a['hreflang']: a['href'] for a in soup.select('link[hreflang]')} == {
        code: SITE + path for code, path in paths.items()}
    other = 'en' if lang == 'ja' else 'ja'
    assert soup.select_one(f'a[hreflang="{other}"][href="{paths[other]}"]')
    assert not soup.select_one('meta[name=robots][content*="noindex"]')
    for a in soup.select('a[href^="#"]'):
        if len(a['href']) > 1:
            assert soup.find(id=a['href'][1:]), (route, a['href'])
    if lang == 'en':
        for nav in soup.select('[data-article-language]'):
            nav.decompose()
        assert not re.search('[ぁ-んァ-ヿ一-龯]', soup.body.get_text()), url
        assert not soup.select('main [lang="ja"], a[href="#vf-ja"]')
    else:
        assert re.search('[ぁ-んァ-ヿ]', soup.main.get_text()), url
    if tutorial:
        assert [v['lang'] for v in soup.select('video')] == [lang]
        assert [v['srclang'] for v in soup.select('video track')] == [lang]
        data = [json.loads(s.string) for s in soup.select('script[type="application/ld+json"]')]
        article = next(s for s in data if s['@type'] == 'Article')
        video = article['video']
        videos = video if isinstance(video, list) else [video]
        assert len(videos) == 1 and videos[0]['inLanguage'] == lang
        assert videos[0]['contentUrl'] == SITE + soup.video['src']
    else:
        assert all(soup.find(id=k) for k in ('file','export','demo','results','clear'))
        assert soup.select_one(f'.app-promo a img[src="/assets/brand/app-store-badges/{lang}.svg"]')


for route in ('/hdr-video-checker/', '/guides/hdr-to-sdr-iphone/', '/guides/batch-convert-hdr-videos-iphone/'):
    for lang in ('en', 'ja'):
        path = ROOT / route.strip('/')
        html = (path / ('ja/index.html' if lang == 'ja' else 'index.html')).read_text()
        guide = guides.get(path.name)
        check(html, route, lang, guide)
        if guide and lang == 'en':
            check(render(html, guide), route, lang, guide)
print('Passed all six pages and both English guide renders.')
