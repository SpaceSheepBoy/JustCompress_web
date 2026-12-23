"""Regressions for complete legacy guides and truthful generated FAQ output."""
from pathlib import Path
import json,subprocess,tempfile,shutil
from bs4 import BeautifulSoup
from urllib.parse import parse_qsl, urlencode, urlsplit
from seo_metadata import COPY, normalize
ROOT=Path(__file__).resolve().parents[1]
for route, app_id in COPY['smart_app_banners'].items():
 raw = (ROOT / route.strip('/') / 'index.html').read_text()
 page = BeautifulSoup(raw, 'html.parser')
 banners = page.select('head meta[name="apple-itunes-app"]')
 assert len(banners) == 1 and banners[0]['content'] == f'app-id={app_id}', route
 badges = page.select('a.guide-store-badge[href]')
 assert badges, route
 for badge in badges:
  url = urlsplit(badge['href'])
  assert url.scheme == 'https' and url.hostname == 'apps.apple.com' and url.path.endswith('/id' + app_id), route
 assert normalize(raw, route) == raw, route
for p in json.loads((ROOT/'scripts/seo-content.json').read_text()):
 s=BeautifulSoup((ROOT/p['slug']/'index.html').read_text(),'html.parser')
 text=s.get_text(' ',strip=True)
 if p.get('storeCampaign'):
  base = urlsplit(p['primaryCta'])
  query = dict(parse_qsl(base.query))
  query.update(pt='128501272', ct=p['storeCampaign'], mt='8')
  expected = base._replace(query=urlencode(query)).geturl()
  badges = s.select('a.guide-store-badge')
  assert badges and all(badge['href'] == expected for badge in badges), p['slug']
 for row in p['sections']:
  heading,body = (row['heading'],row['body']) if isinstance(row,dict) else row
  if p.get('taskGuide'):
   section=next(node.parent for node in s.select('article section > h2') if node.get_text(strip=True)==heading)
   assert [el.get_text(strip=True) for el in section.find_all('p',recursive=False)]==body.split('\n\n'),(p['slug'],'missing paragraph or wrong order')
  else:
   assert heading in text and body in text,(p['slug'],'missing maintained section')
 if p.get('taskGuide'):
  slug=p['taskGuide']['app']
  link='/'+p['slug']+'/'
  for src in [ROOT/'index.html',ROOT/'guides/index.html',ROOT/'apps'/slug/'index.html']:
   assert f'href="{link}"' in src.read_text(),(src,link)
  assert len(s.select('tbody tr'))==p['taskGuide']['rows']
  assert [el.get_text(strip=True) for el in s.select('#steps li')]==[r['text'] for r in p['steps']]
  if not p.get('storeCampaign'):
   assert s.select_one('.guide-store-badge')['href']==p['primaryCta']
  assert len(s.select('img[fetchpriority=high]'))==1
  for x in s.select('img'):
   assert (ROOT/x['src'].lstrip('/')).is_file(),x
  assert bool(s.select('#calculator'))==(slug in {'dpi','pdf-compressor','audio-sync'})
 assert len(s.select('h1'))==1
 assert s.select_one('img[alt]')
 for node in s.select('script[type="application/ld+json"]'):json.loads(node.string)
 assert '100MB' not in text and '16MB' not in text
 assert s.select_one('link[rel="canonical"]')['href']=='https://justcompress.online/'+p['slug']+'/'
for f in (ROOT/'blog').glob('*/index.html'):
 s=BeautifulSoup(f.read_text(),'html.parser');a=s.select_one('article.prose')
 assert s.select_one('#full-guide[open]') and s.select_one('a[href*="apps.apple.com"]'),(f,'missing open guide or store CTA')
 assert a and len(a.select('h2'))>=5,(f,'truncated article')
 assert a.select_one('img[alt]'),(f,'missing explanatory image')
 for script in s.select('script[type="application/ld+json"]'):
  data=json.loads(script.string)
  if data.get('@type')=='FAQPage':
   for q in data['mainEntity']:assert q['acceptedAnswer']['text'] in a.get_text(' ',strip=True),(f,'FAQ differs from visible answer')
assert 'jc_blog_views' not in (ROOT/'blog/index.html').read_text()
# A realistic compacting fixture proves that all sections and steps survive the layout pass.
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'scripts').mkdir();(p/'assets').mkdir()
 shutil.copy(ROOT/'scripts/compact-pages.py',p/'scripts/compact-pages.py')
 html='<html><head></head><body><article class="prose"><p>First sentence. Essential second sentence.</p><h2>Keep this heading</h2><p>Keep the entire explanation.</p><ol>'+''.join('<li>Step '+str(i)+'</li>' for i in range(6))+'</ol></article></body></html>'
 (p/'index.html').write_text(html)
 subprocess.run(['python3',str(p/'scripts/compact-pages.py')],check=True,capture_output=True)
 s=BeautifulSoup((p/'index.html').read_text(),'html.parser')
 assert 'Essential second sentence.' in s.get_text() and s.h2 and len(s.select('article li'))==6
print('PASS: complete maintained sections, FAQ/body parity, metadata, diagrams, no synthetic counts, non-destructive compacting')
