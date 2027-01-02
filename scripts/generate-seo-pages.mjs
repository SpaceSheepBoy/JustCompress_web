// Maintained legacy URLs. Rebuild complete articles without compacting their answers.
import fs from 'node:fs';
import {renderTask} from './guide-layouts/task-articles.mjs';
import {guideDirectory, updateGuideDates} from './guide-index.mjs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
const root = path.resolve(new URL('..', import.meta.url).pathname);
const site = 'https://justcompress.online';
// ID-bearing records retain their translation identity when reordered or edited.
const pages = JSON.parse(fs.readFileSync(path.join(root, 'scripts/seo-content.json'), 'utf8')).map(page => ({...page,
  ...Object.fromEntries(['cards','sections','faqs','sources','related'].map(field => [field,page[field].map(row => Array.isArray(row) ? row : field==='sources'||field==='related' ? [row.label,row.url] : [row.heading,row.body])])),
  steps:page.steps.map(step => typeof step==='string' ? step : step.text)
}));
// Every newly published article requires a useful photographic/example bitmap.
for(const p of pages.filter(p=>p.published>='2026-10-28')) {
 if (p.published >= '2026-12-17' && p.appId && !p.appScreen) {
   throw new Error('Add a task-specific app screenshot and a matching instruction to ' + p.slug);
 }
 if(!p.photoExample?.src || !p.photoExample.provenance || !p.i18n?.photo?.alt || !p.i18n?.photo?.caption || !fs.existsSync(path.join(root,p.photoExample.src.replace(/^\//,''))))throw new Error('Missing required article photo/example and provenance: '+p.slug);
}
for(const p of pages.filter(p=>p.photoExample?.kind==='source-output-comparison')) {
 if(!p.photoExample.beforeSrc || p.photoExample.beforeSrc===p.photoExample.src || !p.i18n.photo.beforeAlt || !fs.existsSync(path.join(root,p.photoExample.beforeSrc.replace(/^\//,''))))throw new Error('Missing distinct source/output images: '+p.slug);
}
execFileSync('python3',[path.join(root,'scripts/article_i18n.py'),'check'],{stdio:'inherit'});
const products = JSON.parse(fs.readFileSync(path.join(root, 'scripts/tutorial-products.json'), 'utf8'));
const esc = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const ld = value => `<script type="application/ld+json">${JSON.stringify({'@context':'https://schema.org', ...value}).replaceAll('</', '<\\/')}</script>`;
const links = [['Guides','/guides/'],['Free tools','/tools/'],['Apps','/apps/'],['Blog','/blog/']];
function workflow(page) {
 const d=page.i18n.diagram;
 return '<div class="diagnostic-flow" role="group" aria-label="'+esc(page.figureAlt)+'">'+[['step-limit','limit-accounts','limit-total'],['step-copy','copy-details','copy-original'],['step-delivery','delivery-options','delivery-access']].map(keys=>'<div><h3>'+esc(d[keys[0]])+'</h3><p>'+esc(d[keys[1]])+'</p><p>'+esc(d[keys[2]])+'</p></div>').join('')+'</div>';
}
function photographicExample(page) {
 if(!page.photoExample)return '';
 const p=page.photoExample,t=page.i18n.photo;
 let image=`<img src="${esc(p.src)}" width="${p.width}" height="${p.height}" alt="${esc(t.alt)}" ${page.appScreen ? 'loading="lazy"' : 'fetchpriority="high"'} decoding="async">`;
 if(p.kind==='source-output-comparison')return `<figure class="article-photo"><div class="photo-comparison source-output-comparison"><div><h3>${esc(t.before)}</h3><img src="${esc(p.beforeSrc)}" width="${p.width}" height="${p.height}" alt="${esc(t.beforeAlt)}" decoding="async"></div><div><h3>${esc(t.after)}</h3>${image}</div></div><figcaption>${esc(t.caption)}</figcaption></figure>`;
 if(p.kind==='app-screenshot')image=`<a href="${esc(p.src)}" aria-label="Open full-size App screen">${image}</a>`;
 if(p.kind==='format-compatibility')return `<figure class="article-photo"><div class="photo-comparison format-compatibility"><div class="format-card format-blocked"><h3>${esc(t.before)}</h3><div class="format-unavailable" aria-label="${esc(t.blocked)}"><span class="format-file-icon" aria-hidden="true">.HEIC</span><strong>${esc(t.originalFile)}</strong><p>${esc(t.blocked)}</p></div></div><div class="format-card format-ready"><h3>${esc(t.after)}</h3>${image}<div class="format-result"><strong>${esc(t.compatibleFile)}</strong><p>${esc(t.ready)}</p></div></div></div><figcaption>${esc(t.caption)}</figcaption></figure>`;
 if(p.kind==='format-comparison'||p.kind==='clean-source-comparison')return `<figure class="article-photo"><div class="photo-comparison"><div><h3>${esc(t.before)}</h3><div class="caption-frame">${image}${p.kind==='clean-source-comparison'?`<span class="example-subtitle">${esc(t.subtitle)}</span>`:''}</div></div><div><h3>${esc(t.after)}</h3><div class="caption-frame">${image}</div></div></div><figcaption>${esc(t.caption)}</figcaption></figure>`;
 return p.kind==='caption-comparison' ? `<figure class="article-photo"><div class="photo-comparison"><div><h3>${esc(t.before)}</h3><div class="caption-frame">${image}</div></div><div><h3>${esc(t.after)}</h3><div class="caption-frame">${image}<span class="example-subtitle">${esc(t.subtitle)}</span></div></div></div><figcaption>${esc(t.caption)}</figcaption></figure>` : `<figure class="article-photo${p.kind==='app-screenshot'?' screenshot':''}">${image}<figcaption>${esc(t.caption)}</figcaption></figure>`;
}
function appGuideHeader(page, product, storeUrl, heading) {
  const shot = page.appScreen;
  if (!/^\/assets\/guides\/[a-z0-9-]+-app\.webp$/.test(shot.src) ||
      !fs.existsSync(path.join(root, shot.src)) || !shot.alt || !shot.hint ||
      !Number.isInteger(shot.width) || !Number.isInteger(shot.height)) {
    throw new Error('Invalid app screenshot for ' + page.slug);
  }
  return `<header class="guide-heading app-guide">
    <div>${heading}
      <aside class="guide-cta app-intro">
        <strong>${esc(product.name)}</strong>
        <p>${esc(shot.hint)}</p>
        <a class="guide-store-badge" href="${esc(storeUrl)}"><img src="/assets/brand/app-store-badges/en.svg" width="180" height="60" alt="Download on the App Store"></a>
      </aside>
    </div>
    <figure>
      <a href="${esc(shot.src)}"><img src="${esc(shot.src)}" width="${shot.width}" height="${shot.height}" alt="${esc(shot.alt)}" fetchpriority="high"></a>
      <figcaption>${esc(shot.source)} · <a href="${esc(shot.src)}">View full size</a></figcaption>
    </figure>
  </header>`;
}

const appGuideStyle = `<style>
.guide-heading.app-guide{display:grid;grid-template-columns:minmax(0,1fr) min(30%,290px);gap:clamp(24px,5vw,72px);max-width:100%;align-items:center}
.app-guide figure{margin:0 auto;width:min(100%,290px);text-align:center}
.app-guide figure img{display:block;width:100%;height:auto;border-radius:20px;box-shadow:0 6px 24px #2413421a}
.app-guide figcaption{font-size:14px;margin-top:12px;color:#625b6e}
.app-guide .app-intro{display:block;padding:20px 24px;margin:20px 0 0}
.app-guide .app-intro strong{font-size:21px}
.app-guide .app-intro p{font-size:17px;line-height:1.5;margin:6px 0 0}
.app-guide .app-intro .guide-store-badge{display:block;width:min(100%,180px);margin-top:16px}
@media(max-width:760px){
  .guide-heading.app-guide{grid-template-columns:minmax(0,1fr);gap:22px}
  .app-guide .app-intro{padding:16px}
  .app-guide .guide-lede{font-size:17px;line-height:1.5}
  .guide-heading.app-guide h1{font-size:clamp(30px,8vw,40px)}
}
</style>`;

const tasksOnly = process.argv.includes('--task-guides');
const selected = pages.filter(p => !tasksOnly || p.taskGuide);
const tools = JSON.parse(execFileSync('python3',['-B','-c',
  'import json,field_guides as f; print(json.dumps({s:f.calculator(s) for s in f.CALCULATORS}))'
],{cwd:path.join(root,'scripts'),encoding:'utf8'}));
function render(page) {
  if (page.video && (!/^[A-Za-z0-9_-]{11}$/.test(page.video.id) || !/^\/assets\/guides\/[a-z0-9-]+\.jpg$/.test(page.video.poster))) throw new Error('Invalid tutorial video reference');
  const labels={jump:'In this guide',choose:'Choose the approach',steps:'Follow the checks',details:'Read the details',chooseHeading:'Choose the approach before changing the file',stepsHeading:'Three checks before you send',...page.i18n?.ui};
  const url = `${site}/${page.slug}/`, product = page.taskGuide ? {name:page.taskGuide.name, url:page.primaryCta} : products[page.appId];
  if (!fs.existsSync(path.join(root, 'assets/brand/app-store-badges/en.svg'))) throw new Error('Official English App Store badge is required');
  const podcastExports = page.slug === 'guides/compress-podcast-mp3-for-upload-iphone'
    ? fs.readFileSync(path.join(root, 'scripts/guide-layouts/podcast-upload-exports.html'), 'utf8') : '';
  const listeningTest = page.slug === 'guides/aac-vs-mp3'
    ? fs.readFileSync(path.join(root, 'scripts/guide-layouts/aac-mp3-listening-test.html'), 'utf8') : '';
  // A 240px badge cap keeps quarter-height clear space below 21px; use 24px local spacing.
  const dpiGuide = page.slug === 'guides/change-72-to-300-dpi';
  let storeUrl = dpiGuide ? 'https://apps.apple.com/app/apple-store/id6822865782?pt=128501272&ct=dpi-300-export-20261204&mt=8' : product.url;
  if (page.storeCampaign) {
    const link = new URL(storeUrl);
    for (const [key, value] of Object.entries({pt:'128501272', ct:page.storeCampaign, mt:'8'})) {
      if (link.searchParams.has(key) && link.searchParams.get(key) !== value) {
        throw new Error('Conflicting App Store campaign for ' + page.slug);
      }
      link.searchParams.set(key, value);
    }
    storeUrl = link.href;
  }
  const download = `<aside class="guide-cta" style="padding:24px;gap:24px"><div><strong>${esc(product.name)}</strong><p>Our App by Space Sheep Studio. See the App Store for current access and purchase options.</p></div><a class="guide-store-badge" style="width:min(100%,240px);margin:24px 0 0" href="${esc(storeUrl)}"><img src="/assets/brand/app-store-badges/en.svg" width="240" height="80" alt="Download on the App Store"></a></aside>`;
  const heading = `<p class="guide-eyebrow">${esc(page.tag)} · REVIEWED <time datetime="${page.reviewed}">${page.reviewed}</time></p><h1>${esc(page.title)}</h1><p class="guide-lede">${esc(page.direct)}</p>`;
  const schema = ld({'@type':'Article',headline:page.title,description:page.description,...(page.published?{datePublished:page.published}:{}),dateModified:page.reviewed,mainEntityOfPage:url,author:{'@type':'Organization',name:'Space Sheep Studio'},publisher:{'@type':'Organization',name:'Space Sheep Studio'}})
    + ld({'@type':'BreadcrumbList',itemListElement:[{'@type':'ListItem',position:1,name:'Just Compress',item:site+'/'},{'@type':'ListItem',position:2,name:'Guides',item:site+'/guides/'},{'@type':'ListItem',position:3,name:page.title,item:url}]})
    + (page.faqs.length ? ld({'@type':'FAQPage',mainEntity:page.faqs.map(([q,a])=>({'@type':'Question',name:q,acceptedAnswer:{'@type':'Answer',text:a}}))}) : '');
  if (page.taskGuide) {
    return renderTask(page, {esc,root,site,schema,download,calculator:tools[page.taskGuide.app]});
  }
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(page.title)} | Just Compress</title><meta name="description" content="${esc(page.description)}"><link rel="canonical" href="${url}">
<meta property="og:title" content="${esc(page.title)}"><meta property="og:description" content="${esc(page.description)}"><meta property="og:type" content="article"><meta property="og:url" content="${url}"><meta property="og:image" content="${site}${page.figure}">
<link rel="icon" href="/assets/icons/just-compress-icon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/tutorial-guides.css?v=20261108-badges"><link rel="stylesheet" href="/assets/legacy-guides.css?v=20261024">
${page.workflowHtml?`<style>.diagnostic-flow{background:#eaf2fb;padding:16px;border-radius:18px;display:grid;gap:22px}.diagnostic-flow>div{background:white;border:1px solid #a7c3dd;border-radius:14px;padding:18px;position:relative}.diagnostic-flow h3{font-size:1.2rem;margin:0 0 10px}.diagnostic-flow p{font-size:1.05rem;line-height:1.5;margin:6px 0}.diagnostic-flow>div+div:before{content:"↓";position:absolute;top:-26px;left:48%;font-size:22px;color:#284f77}</style>`:""}${page.photoExample?`<style>.article-photo{margin:20px 0 32px!important}.article-photo img{display:block;width:100%;height:auto;border-radius:14px;aspect-ratio:auto;object-fit:contain}${page.photoExample.kind==='app-screenshot'?'.article-photo.screenshot{max-width:420px;margin-inline:auto!important}.article-photo.screenshot img{aspect-ratio:auto;object-fit:contain}':''}.article-photo figcaption{font-size:.9rem;line-height:1.5;margin-top:10px;color:#535260}.photo-comparison{display:grid;grid-template-columns:1fr 1fr;gap:20px}.source-output-comparison img{aspect-ratio:auto;object-fit:contain}.photo-comparison h3{font-size:1.08rem;margin:0 0 10px}.format-card{padding:16px;border:1px solid #ddd;border-radius:16px;min-width:0}.format-blocked{background:#fff3f0;border-color:#e9b9ad}.format-ready{background:#f0f8f1;border-color:#b4d8bb}.format-unavailable{min-height:250px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:16px;gap:16px}.format-file-icon{display:grid;place-items:center;border:3px solid #b44933;border-radius:12px;width:106px;height:132px;color:#a33a25;font-size:1.5rem;font-weight:750;background:#fff}.format-unavailable p,.format-result p{margin:0;font-size:1rem;line-height:1.5}.format-result{padding-top:12px;display:grid;gap:5px}.format-result strong{color:#21633a}.caption-frame{position:relative}.example-subtitle{position:absolute;bottom:8%;left:5%;right:5%;width:max-content;max-width:90%;margin:auto;background:#111e;color:#fff;border-radius:5px;padding:7px 10px;text-align:center;font-size:clamp(16px,2vw,23px);line-height:1.3;font-weight:700}.guide-page .guide-article{max-width:100%}@media(max-width:680px){.photo-comparison{grid-template-columns:1fr;gap:20px}}</style>`:''}${page.appScreen ? appGuideStyle : ''}${schema}<script defer src="/assets/posthog-init.js?v=20261022-3"></script></head><body class="guide-page"><div class="guide-shell">
<nav class="guide-nav" aria-label="Main navigation"><a class="guide-brand" href="/">Just Compress</a><div>${links.map(([n,u])=>`<a href="${u}">${n}</a>`).join('')}</div></nav>
<main>${page.appScreen ? appGuideHeader(page, product, storeUrl, heading) : `<header class="guide-heading">${heading}${download}</header>`}
<nav class="repair-jump" aria-label="${esc(labels.jump)}">${dpiGuide ? '<a href="#iphone-export">Export on iPhone</a>' : ''}<a href="#choose">${esc(labels.choose)}</a><a href="#steps">${esc(labels.steps)}</a><a href="#details">${esc(labels.details)}</a></nav>
<article class="guide-article" data-maintained-article>
${dpiGuide ? fs.readFileSync(path.join(root, 'scripts/dpi-export-check.html'), 'utf8') : ''}${page.appScreen ? '' : photographicExample(page)}
${page.video?`<section aria-label="Related video"><h2>${esc(page.video.title)}</h2><a href="https://www.youtube.com/watch?v=${page.video.id}"><img style="display:block;width:100%;height:auto;border-radius:14px" src="${esc(page.video.poster)}" width="480" height="360" alt="${esc(page.video.title)} video preview" loading="lazy"><p>▶ Watch on YouTube</p></a></section>`:''}
<section id="choose"><h2>${esc(labels.chooseHeading)}</h2>${listeningTest}<div class="repair-cards">${page.cards.map(([h,b])=>`<div><h3>${esc(h)}</h3><p>${esc(b)}</p></div>`).join('')}</div>
${page.omitWorkflow?'':`<figure id="workflow">${page.workflowHtml?workflow(page):`<img src="${page.figure}" alt="${esc(page.figureAlt)}" width="${page.figureWidth||640}" height="${page.figureHeight||580}">`}<figcaption>${esc(page.figureCaption)}</figcaption></figure>`}</section>
<section id="steps"><h2>${esc(labels.stepsHeading)}</h2><ol>${page.steps.map(s=>`<li>${esc(s)}</li>`).join('')}</ol>${page.workflowHtml?'':`<p><a class="guide-button" href="${page.primaryCta}">${esc(page.primaryCtaLabel||('Open the free '+(page.appId==='6769762323'?'PDF':'video')+' compressor'))} ↗</a></p>`}</section>
${page.appScreen ? photographicExample(page) : ''}<section id="details">${page.sections.map(([h,b])=>`<h2>${esc(h)}</h2><p>${esc(b)}</p>`).join('')}${podcastExports}</section>
${download}
${page.faqs.length?`<section class="guide-faq"><h2>Common questions</h2>${page.faqs.map(([q,a])=>`<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}</section>`:''}
<section><h2>Sources and scope</h2><p>Official help checked on ${page.reviewed}. Limits and interfaces may change. Read the relevant section for your platform and account.</p><ul>${page.sources.map(([n,u])=>`<li><a href="${esc(u)}">${esc(n)}</a></li>`).join('')}</ul></section>
<section><h2>Related guides</h2><ul>${page.related.map(([n,u])=>`<li><a href="${u}">${esc(n)}</a></li>`).join('')}</ul></section>
</article></main><footer class="guide-footer"><span>© 2026 Space Sheep Studio</span><a href="/guides/">Guides</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/support/">Support</a></footer></div></body></html>\n`;
}
for (const page of selected) {
  const dir = path.join(root, page.slug);
  fs.mkdirSync(dir, {recursive:true});
  fs.writeFileSync(path.join(dir,'index.html'),render(page));
}
// Touch dates only for the articles actually revised, preserving their original URLs.
const sitemapPath=path.join(root,'scripts/page-inventory.xml');
const llmsPath=path.join(root,'llms.txt');
if(fs.existsSync(llmsPath)){
  let lines=fs.readFileSync(llmsPath,'utf8').split('\n');
  for(const page of selected){const url=`${site}/${page.slug}/`;lines=lines.map(line=>line.includes(url)?`- [${page.title}](${url}): ${page.description}`:line);}
  fs.writeFileSync(llmsPath,lines.join('\n'));
}
console.log(`Generated ${selected.length} complete guides at their existing URLs`);
execFileSync('python3',[path.join(root,'scripts/article_i18n.py'),'build',...(tasksOnly?['--only',...selected.map(p=>p.i18n.id)]:[])],{stdio:'inherit'});

// Structured records own their discovery links, without inventing translations.
const enrolled=pages.filter(p=>p.published);
const directory = path.join(root, 'guides/index.html');
fs.writeFileSync(directory, guideDirectory(fs.readFileSync(directory, 'utf8'), enrolled, esc));
// Render one list from all published records, even on a partial build.
const destinations = new Set(selected.flatMap(p => [
  p.slug + '/index.html', p.published && p.discoveryBacklink
]).filter(Boolean));
execFileSync('python3',['-B',path.join(root,'scripts/guide_backlinks.py'), ...destinations],{stdio:'inherit'});
let currentMap=fs.readFileSync(sitemapPath,'utf8');
for(const p of enrolled){const url=site+'/'+p.slug+'/';if(!currentMap.includes('<loc>'+url+'</loc>'))currentMap=currentMap.replace('</urlset>','<url><loc>'+url+'</loc><lastmod>'+p.reviewed+'</lastmod></url>\n</urlset>');}
fs.writeFileSync(sitemapPath, updateGuideDates(currentMap, site, pages));
execFileSync('python3',['-B',path.join(root,'scripts/task_routes.py')],{stdio:'inherit'});
execFileSync('python3',[path.join(root,'scripts/seo_metadata.py'),...selected.map(page=>page.slug+'/index.html')],{stdio:'inherit'});
execFileSync('python3',[path.join(root,'scripts/optimize-web-images.py')],{stdio:'inherit'});

execFileSync('python3', ['-B', path.join(root, 'scripts/google_focus.py')], {stdio:'inherit'});
