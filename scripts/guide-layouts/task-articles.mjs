// The structured guide records also provide the English Weblate source.
import fs from 'node:fs';
import path from 'node:path';

export function renderTask(page, {esc, root, site, schema, download, calculator}) {
  const ui = page.i18n.ui, shot = page.appScreen;
  const url = site + '/' + page.slug + '/';
  const image = path.resolve(root, '.' + shot.src);
  if (!image.startsWith(path.resolve(root,'assets') + path.sep) ||
      !/\.(webp|jpg|png)$/.test(image) || !fs.existsSync(image) ||
      !shot.width || !shot.height || !shot.alt || !shot.hint) {
    throw new Error('Invalid guide screenshot for ' + page.slug);
  }
  const lines = Array.from({length:page.taskGuide.rows+1}, (_,r) =>
    [0,1,2].map(c=>esc(ui['cell-'+r+'-'+c])));
  const [head,...rows] = lines;
  const links = items => items.map(([name,href])=>
    '<li><a href="'+esc(href)+'">'+esc(name)+'</a></li>').join('');
  const table = '<table><thead><tr>'+head.map(label=>'<th scope="col">'+label+'</th>').join('')+
    '</tr></thead><tbody>'+rows.map(cells=>'<tr><th scope="row">'+cells[0]+'</th>'+
    cells.slice(1).map((text,j)=>'<td data-label="'+head[j+1]+'">'+text+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
  const explanation = page.sections.map(([title,text])=>'<section><h2>'+esc(title)+'</h2>'+
    text.split('\n\n').map(s=>'<p>'+esc(s)+'</p>').join('')+'</section>').join('');
  const topic = page.taskGuide.app;
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(ui.searchTitle)}</title><meta name="description" content="${esc(page.description)}">
<link rel="canonical" href="${url}"><meta property="og:url" content="${url}">
<meta property="og:title" content="${esc(ui.searchTitle)}"><meta property="og:type" content="article">
<meta property="og:description" content="${esc(page.description)}"><meta property="og:image" content="${site}${esc(shot.src)}"><meta property="og:image:alt" content="${esc(shot.alt)}">
<link rel="icon" href="/assets/icons/just-compress-icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/task-articles.css">
${calculator?'<link rel="stylesheet" href="/assets/field-guides.css"><script defer src="/assets/task-checks.js"></script>':''}
${schema}<script defer src="/assets/posthog-init.js?v=20261022-3"></script></head>
<body class="answer-page"><div class="guide-shell">
<nav class="guide-nav" aria-label="Main navigation"><a href="/">Just Compress</a><a href="/guides/">Guides</a><a href="/apps/">Apps</a></nav>
<main><article data-maintained-article="">
<header class="task-hero${shot.width>shot.height?' wide':''}">
<div><p class="byline">Space Sheep Studio · <time datetime="${page.reviewed}">${page.reviewed}</time></p>
<h1>${esc(page.title)}</h1><p class="guide-lede">${esc(page.direct)}</p>
<nav class="jumps" aria-label="In this guide"><a href="#compare">Compare</a><a href="#steps">Steps</a>${calculator?'<a href="#calculator">Calculator</a>':''}<a href="#faq">Questions</a></nav></div>
<figure><a href="${esc(shot.src)}"><img fetchpriority="high" src="${esc(shot.src)}" width="${shot.width}" height="${shot.height}" alt="${esc(shot.alt)}"></a>
<figcaption>${esc(shot.hint)} <a href="${esc(shot.src)}">View full size</a></figcaption></figure>
</header>
<section id="compare"><h2>${esc(ui.chooseHeading)}</h2>${table}</section>
${calculator?'<section class="field-guide" id="calculator">'+calculator+'</section>':''}
<section id="steps"><h2>${esc(ui.stepsHeading)}</h2><ol>${page.steps.map(t=>'<li>'+esc(t)+'</li>').join('')}</ol></section>
${explanation}
${download}
<section id="faq"><h2>Common questions</h2>${page.faqs.map(([q,a])=>'<h3>'+esc(q)+'</h3><p>'+esc(a)+'</p>').join('')}</section>
<section class="reading"><div><h2>References</h2><ul>${links(page.sources)}</ul></div><div><h2>Related help</h2><ul>${links(page.related)}</ul></div></section>
</article></main>
<footer><span>© 2026 Space Sheep Studio</span><a href="/guides/">Guides</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/support/">Support</a></footer>
</div></body></html>\n`;
}
