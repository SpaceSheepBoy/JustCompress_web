"""Rebuild just the two English VideoFix guides with python3 scripts/videofix_guides.py."""
from html import escape
import json
from pathlib import Path
from bs4 import BeautifulSoup
from article_image_overrides import normalize as add_illustration
from official_article_badges import normalize as add_badge

ROOT = Path(__file__).resolve().parents[1]
CSS = '/assets/videofix-guides.css?v=20261217'
TOPICS = {
    'pc': ('pc-check', 'Check playback on a PC', 'A phone and a computer show the same kayaker in a red kayak.',
           'AI illustration. Compare the same moment on both devices. The colors here are illustrative.'),
    'batch': ('archive', 'Organize older recordings', 'Three original clips, one test copy and two empty spaces for the rest.',
              'AI illustration. Keep the three originals and test a single copy before making the other two.'),
}


def player(topic, lang, label):
    path = f'/videos/videofix-{topic}-{lang}'
    track = 'English' if lang == 'en' else '日本語'
    return f'''<video controls playsinline preload="none" lang="{lang}" width="720" height="1280"
            aria-label="{label}" poster="{path}.jpg" src="{path}.mp4">
            <track kind="captions" src="{path}.vtt" srclang="{lang}" label="{track}"/>
            <a href="{path}.mp4">{label}</a></video>'''


def example(topic, sections):
    anchor, _, alt, caption = TOPICS[topic]
    def heading(n):
        title, text = sections[n - 1]
        tag = 'h2' if n == 1 else 'h3'
        return f'<{tag} id="section-{n}">{escape(title)}</{tag}><p>{escape(text)}</p>'

    image = f'''<figure class="vf-example">
        <img src="/assets/guides/videofix-{anchor}.webp" width="1536" height="1024" loading="lazy"
             decoding="async" alt="{alt}"><figcaption>{caption}</figcaption></figure>'''
    if topic == 'pc':
        return f'''<section id="{anchor}">{heading(1)}
        <ol>
          <li>On the PC, pause on a face beside a bright window, or a shot with both sky and shadow. Note the time.</li>
          <li>Open the same file in another player on that monitor. Check the same moment. If the colors look right there, you can use that player and keep your archive as it is.</li>
          <li>If both players look pale, open <strong>Settings → System → Display</strong> in Windows 11.
           Select the screen you use and <a href="https://support.microsoft.com/en-us/windows/hardware/display-graphics/hdr-settings-in-windows">check its HDR support and settings</a>.</li>
        </ol>{image}
        {heading(2)}
        <p><a href="/hdr-video-checker/">Check both files locally</a>. If the original shows HLG or PQ and the copy shows SDR, the tags changed along the way. Start with the original. Matching tags alone cannot prove two files are identical. If HDR is uncertain, check the source before converting.</p>
        {heading(3)}
        <p><a href="/guides/hdr-vs-hevc-vs-mp4/">Read the format and color labels</a>.</p>
        {heading(4)}
        <p>If only the HDR version looks pale, keep the SDR copy for that player.
        <a href="/guides/batch-convert-hdr-videos-iphone/#archive">Make viewing copies of the rest</a>.</p>
        </section>'''
    return f'''<section id="{anchor}">{heading(1)}
        <p><a href="/guides/pick-hdr-clips-before-sdr-batch/">Check which clips are HDR</a>.
        MOV files can contain HDR or SDR. Set unclear cases aside. Group only the clips that need the same resolution and frame rate.</p>
        {heading(2)}{image}
        <ol>
          <li><strong>Originals.</strong> Keep all three source clips here. Back them up separately.</li>
          <li><strong>Test.</strong> Put one short SDR copy here. If it looks pale on your PC,
          <a href="/guides/hdr-to-sdr-iphone/#pc-check">check playback before converting more</a>.</li>
          <li><strong>For PC.</strong> Move the successful test copy here. Convert just the other two clips. Add each copy after you have checked it.</li>
        </ol>
        <p>Count the files in <strong>For PC</strong>. You should have three. If you have four, check whether you converted the test clip twice.</p>
        {heading(3)}{heading(4)}
        <p>Already working in iMovie? <a href="https://support.apple.com/en-us/102241">See Apple’s SDR sharing options</a>.</p>
        </section>'''


def render(raw, guide):
    """Keep the original page shell, traffic attribution, video and related links."""
    topic = guide['videofix_case']
    anchor, link, _, _ = TOPICS[topic]
    title, ja_title = {
        'pc': ('Make one SDR copy for your PC', 'iPhoneの動画がパソコンで白っぽく見えるときは？'),
        'batch': ('Test one clip, then convert the rest', '撮影済みのHDR動画をまとめてSDRに変換する方法'),
    }[topic]
    soup = BeautifulSoup(raw, 'html.parser')
    # The generic generator also adds a header badge. These pages use one in the article.
    for extra in soup.select('main > aside.guide-cta'):
        extra.decompose()
    article = soup.select_one('article.guide-article')
    youtube = article.select_one('section.guide-video')
    badge = article.select_one('aside.guide-cta')
    badge.select_one('a.guide-store-badge')['href'] = guide['store_link']
    related = article.find_all('section', recursive=False)[-1]
    if not related.select_one('a[href="/guides/"]') or guide['video'] not in youtube.iframe['src']:
        raise ValueError(f'Unexpected guide layout for {guide["slug"]}')
    app_link = related.select_one('a[href="/apps/videofix/"]')
    if app_link:
        app_link.string = 'VideoFix for iPhone'
    heading = soup.select_one('header.guide-heading')
    heading.select_one('.guide-eyebrow').string = 'IPHONE GUIDE · UPDATED ' + guide['modified']
    lead = guide['problem_summary']
    heading.select_one('.guide-lede').string = lead
    for meta in soup.select('meta[name="description"],meta[property="og:description"],meta[name="twitter:description"]'):
        meta['content'] = lead
    old = heading.select_one('.vf-nav')
    if old:
        old.decompose()
    heading.append(BeautifulSoup(f'''<div class="vf-nav">
        <a href="#vf-steps">Watch the steps</a><a href="#{anchor}">{link}</a><a href="#vf-ja" lang="ja">日本語の手順と動画</a>
        </div>''', 'html.parser'))
    if not soup.select_one('link[href^="/assets/videofix-guides.css"]'):
        soup.head.append(soup.new_tag('link', rel='stylesheet', href=CSS))
    for node in soup.select('script[type="application/ld+json"]'):
        detail = json.loads(node.string)
        if detail.get('@type') == 'Article':
            detail['dateModified'] = guide['modified']
            detail['description'] = lead
            detail['video'] = []
            for lang, name, summary in [('en', title, lead), ('ja', ja_title, guide['steps_ja'][0])]:
                media = f'https://justcompress.online/videos/videofix-{topic}-{lang}'
                detail['video'].append({
                    '@type': 'VideoObject', 'name': name, 'inLanguage': lang,
                    'description': summary, 'contentUrl': media + '.mp4',
                    'thumbnailUrl': media + '.jpg', 'uploadDate': guide['shorts_date'],
                    'duration': guide['shorts_durations'][lang]
                })
            node.string = json.dumps(detail, ensure_ascii=False).replace('</', '<\\/')
    steps = ''.join(f'<li>{escape(text)}</li>' for text in guide['steps'])
    ja_steps = ''.join(f'<li>{escape(text)}</li>' for text in guide['steps_ja'])
    faq = ''.join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q, a in guide['faq'])
    content = f'''<section id="vf-steps"><h2>{title}</h2>
      <div class="vf-watch">
        {player(topic, 'en', title)}
        <div><ol>{steps}</ol>
         <p class="vf-note">The videos show an earlier interface. These steps use VideoFix 1.0.13. Each successful conversion counts as one of the first three free conversions, even in a batch.</p>
        </div>
      </div>
      <details class="vf-language"><summary>Full walkthrough on YouTube</summary>{youtube}</details>
    </section>
    {example(topic, guide['sections'])}
    <section id="vf-ja" lang="ja">
      <h2>{ja_title}</h2>
      <div class="vf-watch">
        {player(topic, 'ja', ja_title)}
        <div><ol>{ja_steps}</ol>
         <p class="vf-note">動画は以前の画面です。手順はVideoFix 1.0.13に合わせています。最初の3回は無料です。一括変換でも、変換が完了した動画1本につき1回と数えます。4回目以降は購入が必要です。</p>
         <p><a href="/guides/{guide['slug']}/ja/" hreflang="ja">日本語で全文を読む</a></p>
         <p><a href="/apps/videofix/ja/">VideoFixの日本語ページを見る</a></p>
        </div>
      </div>
    </section>
    <section class="guide-faq"><h2>Common questions</h2>{faq}</section>
    {badge}{related}'''
    article.clear()
    article.append(BeautifulSoup(content, 'html.parser'))
    # A clean tutorial build runs before the SEO generator that owns these backlinks.
    for page in json.loads((ROOT / 'scripts/seo-content.json').read_text()):
        if not page.get('published') or page.get('discoveryBacklink') != f'guides/{guide["slug"]}/index.html':
            continue
        marker = 'data-structured-article-backlink-' + page['i18n']['id']
        if not soup.find('section', attrs={marker: True}):
            link = f'<a href="/{escape(page["slug"])}/">{escape(page["title"])}</a>'
            block = f'<section {marker}><h2>Related practical guides</h2><ul><li>{link}</li></ul></section>'
            soup.main.append(BeautifulSoup(block, 'html.parser'))
    return str(soup)


def localized(entry, page, text, lang, url, alternates, languages, root):
    """Render a reviewed tutorial with its native player and local App Store badge."""
    from hashlib import sha256
    from urllib.parse import urljoin

    guide = page['guide']
    topic = guide['videofix_case']
    anchor = TOPICS[topic][0]
    pc = topic == 'pc'
    media = urljoin(url, f'/videos/videofix-{topic}-{lang}')
    figure = urljoin(url, page['figure'])

    def t(key):
        return escape(text[key])

    def link(key):
        return f'<a href="{escape(page["links"][key])}">{t("links."+key)}</a>'

    def paragraph(key):
        return f'<p>{t(key)}</p>'

    def ordered(keys):
        return '<ol>'+''.join(f'<li>{t(key)}</li>' for key in keys)+'</ol>'

    def stylesheet(name):
        version = sha256((root/'assets'/name).read_bytes()).hexdigest()[:12]
        return f'<link rel="stylesheet" href="/assets/{name}?v={version}">'

    styles = ''.join(stylesheet(name) for name in (
        'tutorial-guides.css','i18n.css','videofix-guides.css','videofix-ja.css'))
    video = {'@type':'VideoObject', 'name':text['video.title'], 'inLanguage':lang,
             'description':text['direct'], 'contentUrl':media+'.mp4',
             'thumbnailUrl':media+'.jpg', 'uploadDate':guide['shorts_date'],
             'duration':guide['shorts_durations'][lang]}
    studio = {'@type':'Organization','name':'Space Sheep Studio'}
    article = {'@type':'Article','headline':text['title'],'description':text['description'],
               'inLanguage':lang,'datePublished':entry['translation_date'],'dateModified':page['reviewed'],
               'mainEntityOfPage':url,'author':studio,'publisher':studio,'image':figure,'video':video}
    trail = {'@type':'BreadcrumbList','itemListElement':[
        {'@type':'ListItem','position':i,'name':label,'item':urljoin(url,path)}
        for i,(label,path) in enumerate([('Just Compress','/'), (text['ui.guides'],'/guides/'),
                                         (text['title'],url)],1)]}
    faq_keys = ['faq.original.', 'faq.disc.' if pc else 'faq.size.']
    answers = {'@type':'FAQPage','inLanguage':lang,'mainEntity':[
        {'@type':'Question','name':text[key+'q'],'acceptedAnswer':{'@type':'Answer','text':text[key+'a']}}
        for key in faq_keys]}
    ld = ''.join('<script type="application/ld+json">'+json.dumps(
        {'@context':'https://schema.org',**schema},ensure_ascii=False).replace('</','<\\/')+'</script>'
        for schema in (article,trail,answers))
    faq = ''.join(f'<details><summary>{t(k+"q")}</summary>{paragraph(k+"a")}</details>' for k in faq_keys)
    image = f'''<figure class="vf-example">
        <img src="{page['figure']}" width="1536" height="1024" decoding="async" alt="{t('figureAlt')}">
        <figcaption>{t('figureCaption')}</figcaption></figure>'''
    if pc:
        check = f'''{ordered(['check.pause','check.player','check.system'])}
            <p>{link('support')}</p>{image}
            <h3>{t('details.transfer.heading')}</h3>{paragraph('details.transfer.body')}
            <p>{link('checker')}</p>{paragraph('details.tags')}
            <h3>{t('details.format.heading')}</h3>{paragraph('details.format.body')}
            <p>{link('format')}</p>'''
        samples = ''
    else:
        check = f'''<p>{link('checker')}</p><h3>{t('folders.title')}</h3>{paragraph('folders.body')}
            {image}{ordered(['folders.original','folders.test','folders.destination'])}'''
        samples = f'''<h3>{t('samples.title')}</h3>{paragraph('samples.body')}<p>{link('support')}</p>'''
    steps = ordered(['steps.mode','steps.output','steps.convert','steps.verify'])
    return f'''<!doctype html>
<html lang="{lang}" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t('title')} | Just Compress</title><meta name="description" content="{t('description')}">
<link rel="canonical" href="{url}">{alternates}
<meta property="og:title" content="{t('title')}"><meta property="og:description" content="{t('description')}">
<meta property="og:type" content="article"><meta property="og:url" content="{url}">
<meta property="og:image" content="{figure}"><meta property="og:image:alt" content="{t('figureAlt')}">
<link rel="icon" href="/assets/icons/just-compress-icon.svg">{styles}{ld}
<script defer src="/assets/i18n-ui.js"></script><script defer src="/assets/posthog-init.js?v=20261022-3"></script>
</head><body class="guide-page vf-localized"><div class="guide-shell">
<nav class="guide-nav" aria-label="{t('ui.navigation')}"><a class="guide-brand" href="/">Just Compress</a>
<div><a href="/guides/">{t('ui.guides')}</a><a href="/apps/{lang}/">{t('ui.apps')}</a></div></nav>
{languages}<main><header class="guide-heading">
<p class="guide-eyebrow">{t('ui.tag')} · {t('ui.reviewed')} <time datetime="{page['reviewed']}">{page['reviewed']}</time></p>
<h1>{t('title')}</h1><p class="guide-lede">{t('direct')}</p>
<nav class="vf-nav" aria-label="{t('ui.jump')}"><a href="#{anchor}">{t('ui.check')}</a>
<a href="#vf-ja">{t('ui.watch')}</a><a href="#faq">{t('ui.faq')}</a></nav></header>
<article class="guide-article" data-weblate-article="{entry['id']}">
<section id="{anchor}"><h2>{t('check.title')}</h2>{paragraph('check.body')}{check}</section>
<section id="vf-ja"><h2 id="vf-steps">{t('video.title')}</h2>
<div class="vf-watch article-workflow" role="group" aria-label="{t('video.title')}">
{player(topic, lang, t('video.title'))}<div>{steps}<p class="vf-note">{t('ui.interface')}</p></div></div>
<h3>{t('after.title')}</h3>{paragraph('after.body')}{samples}</section>
<aside class="guide-cta guide-download"><div><strong>{escape(page['store']['trackName'])}</strong>
{paragraph('ui.price')}</div>
<a class="guide-store-badge" href="{escape(page['links']['store'])}">
<img class="official-app-store-badge" src="/assets/brand/app-store-badges/{lang}.svg" width="240" height="88" alt="{t('ui.store')}"></a></aside>
<section class="guide-faq" id="faq"><h2>{t('ui.faq')}</h2>{faq}</section>
<section><h2>{t('ui.related')}</h2><ul><li>{link('next')}</li>
<li><a href="/apps/videofix/{lang}/">{t('ui.app')}</a></li></ul></section>
</article></main><footer class="guide-footer"><span>© 2026 Space Sheep Studio</span>
<a href="/privacy/">{t('ui.privacy')}</a><a href="/terms/">{t('ui.terms')}</a>
<a href="/support/">{t('ui.support')}</a></footer></div></body></html>
'''


def apply():
    guides = json.loads((ROOT / 'scripts/tutorial-guides.json').read_text())
    images = json.loads((ROOT / 'scripts/article-image-overrides.json').read_text())['articles']
    for guide in guides:
        if guide.get('videofix_case') not in TOPICS:
            continue
        path = Path('guides') / guide['slug'] / 'index.html'
        file = ROOT / path
        raw = file.read_text()
        body = add_badge(render(raw, guide), path)
        updated = add_illustration(body, images[path.as_posix()])
        if updated != raw:
            file.write_text(updated)


if __name__ == '__main__':
    apply()
