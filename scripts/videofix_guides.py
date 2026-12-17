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
