"""Add visible problem-first instructions and match the public US listing."""
import json,re
from pathlib import Path
from html import escape as h
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
BASE='https://justcompress.online'
def load(name):
    return json.loads((ROOT/'scripts'/name).read_text())
def dump(data):
    return json.dumps(data,ensure_ascii=False).replace('</','<\\/')
def frag(html):
    return BeautifulSoup(html,'html.parser')
def update(page, app, row):
    src=page.read_text()
    if row['slug']=='cutout':
        src=src.replace('Easy Background Remover',row['name']).replace('White Background Photo Cutout for iPhone | Just Compress','White Background Photo Cutout for iPhone')
    s=frag(src)
    if not s.select_one('link[href="/assets/product-answers.css"]'):
        s.head.append(s.new_tag('link',href='/assets/product-answers.css',rel='stylesheet'))
    for el in s.select('.task-answer,.app-task,[data-extra-product]'):
        el.decompose()
    if not app:
        return s
    slug=row['slug']
    name=h(row['name'])
    guide=''
    if row['guide']:
        guide=f'<a href="/guides/{row["guide"]}/">{h(row["label"])}</a>'
    if slug=='videofix':
        guide+='<a href="/guides/hdr-to-sdr-iphone/ja/" lang="ja">パソコンで白っぽく見えるとき</a><a href="/guides/batch-convert-hdr-videos-iphone/ja/" lang="ja">撮影済みの動画を一括変換</a>'
    scope=' · '.join(f'{device} {version}' for device,version in row['platforms'].items())
    section=frag(f'''<section class="task-answer" id="how-to"><p class="task-scope">{name} · {scope}</p>
<h2>{h(row["question"])}</h2><p>{h(row["answer"])}</p><p class="task-hint">{h(row["check"])}</p>{guide}</section>''')
    anchor=s.select_one('main > nav.depth-jumps') or s.select_one('main > header')
    anchor.insert_after(section)
    for el in s.select('script[type="application/ld+json"]'):
        data=json.loads(el.string)
        if data.get('@type')=='SoftwareApplication':
            data.update(name=row['name'],softwareVersion=app['version'],identifier=app['id'],
                        description=row['answer'],publisher={'@type':'Organization','name':'Space Sheep Studio'},
                        featureList=app['features'])
            el.string=dump(data)
    for text in list(s.find_all(string=re.compile(r'Published iPhone version|US App Store version|Latest published update|Version [\d.]+ · released'))):
        if text.parent.name=='script':continue
        txt=re.sub(r'Published iPhone version [\d.]+ · iOS [\d.]+ or later · US App Store checked (?:[A-Za-z]+ \d+, \d+|\d{4}-\d\d-\d\d)',f'Published iPhone version {app["version"]} · iOS {app["minimum_os"]} or later · US App Store checked {app["checked"]}',str(text))
        txt=re.sub(r'US App Store version [\d.]+ · (iOS|macOS) [\d.]+ or later · Checked \d{4}-\d\d-\d\d',rf'US App Store version {app["version"]} · \1 {app["minimum_os"]} or later · Checked {app["checked"]}',txt)
        if txt.startswith('Version ') and 'released' in txt:
            txt=f'Version {app["version"]} · released {app["release_date"]}'
            if text.parent.find_next_sibling('p') and app.get('release_notes'):
                text.parent.find_next_sibling('p').string=app['release_notes']
        text.replace_with(txt)
    for hdr in s.select('section.product-section > h2'):
        if hdr.text=='Access and purchases' and slug in ('vidkit','photofix','pdf-watermarker','pdf-compressor'):
            hdr.find_next_sibling('p').string=app['access']
    if slug=='vidkit':
        for el in s.select('header p,aside p'):
            if el.text.startswith('Compress videos and convert'):el.string=app['benefit']
        for el in s.select('meta[content]'):
            if 'Compress videos and convert MP4' in el['content']:
                el['content']='Review duplicate videos on iPhone, compare copies and choose what to keep. Compress a separate copy when you only need a smaller file.'
    page.write_text(str(s))
def apply():
    apps={v['slug']:v for v in load('app-portfolio.json')['apps']}
    rows=load('product-answers.json')
    more=load('product-screens.json')
    assert set(apps)|set(more)=={r['slug'] for r in rows}
    catalog=ROOT/'apps/index.html'
    s=update(catalog,None,dict(slug='cutout',name='White Background Photo Cutout'))
    listings=[]
    details={}
    for row in rows:
        slug=row['slug']
        app=apps.get(slug)
        url=row.get('detail_path', '/apps/'+slug+'/')
        details[slug]=url
        if app:
            assert row['name']==app['name'] and app['id']==row['id']
            update(ROOT/'apps'/slug/'index.html',app,row)
        else:
            extra=more[slug]
            name=h(row['name'])
            uid=row['id']
            detail_label='Support' if row.get('detail_path') else 'App details'
            photos=''.join(f'<a href="{url}"><img width="{img["width"]}" height="{img["height"]}" class="catalog-shot" alt="{name} screenshot {j}" src="{img["url"]}" loading="lazy"/></a>' for j,img in enumerate(extra['images'][1:],1))
            card=f'''<article class="app-card" data-extra-product="{uid}" id="{slug}"><a class="catalog-identity" href="{url}"><img class="app-icon" alt="" width="512" height="512" src="{extra["images"][0]["url"]}" loading="lazy"/><div><h2>{name}</h2><p class="benefit">{extra["benefit"]}</p></div></a><figure class="catalog-gallery"><div class="catalog-shots">{photos}</div></figure><input id="name-{uid}" type="hidden" value="{name}"/><div class="actions"><a class="catalog-store-badge" data-store="" href="{h(extra["store"])}" aria-label="Download {name} on the App Store"><img width="120" height="40" alt="Download on the App Store" src="/assets/brand/app-store-badges/en.svg"/></a><button type="button" data-copy="name-{uid}" aria-label="Copy app name: {name}">Copy name</button></div><p><a href="{url}">{detail_label} →</a></p></article>'''
            s.select_one('.app-catalog').append(frag(card))
        card=s.select_one('article#'+slug)
        if slug=='vidkit':card.select_one('.benefit').string=app['benefit']
        link=url+('#how-to' if app else '')
        card.select_one('figure').insert_before(frag(f'<p class="app-task"><a href="{link}">{h(row["question"])}</a></p>'))
        listings.append(f'- [{row["name"]}]({BASE+url}) ({", ".join(row["platforms"])}). {row["question"]} {row["answer"]}')
    for el in s.select('script[type="application/ld+json"]'):
        data=json.loads(el.string)
        if data.get('@type')=='CollectionPage':
            data['mainEntity']['itemListElement']=[dict({'@type':'ListItem'},position=j,name=el.select_one('h2').text,url=BASE+details.get(el['id'], '/apps/'+el['id']+'/')) for j,el in enumerate(s.select('.app-catalog article.app-card'),1)]
            el.string=dump(data)
    catalog.write_text(str(s))
    file=ROOT/'llms.txt'
    raw=file.read_text()
    lead='# Just Compress\n\n> Just Compress offers browser tools for working with PDFs, photos, video and audio. Space Sheep Studio also publishes apps for iPhone and Mac. App features and purchase options vary by platform.\n\n'
    raw=lead+raw[raw.index('## iPhone video playback and color'):]
    raw=raw[:raw.index('## Apps\n')]+'## Apps\n\n'+'\n'.join(listings)+'\n\n## Video playback in Japanese\n\n- [iPhoneの動画がパソコンで白っぽい](https://justcompress.online/guides/hdr-to-sdr-iphone/ja/)\n- [撮影済みのHDR動画をまとめてSDRに変換](https://justcompress.online/guides/batch-convert-hdr-videos-iphone/ja/)\n\n'+raw[raw.index('## Legal, privacy, and support'):]
    from field_guides import apply as publish_guides
    publish_guides()
    file.write_text(re.sub(r'^- .*? legal page\].*?$\n?', '',raw,flags=re.M))
if __name__=='__main__':
    apply()
