// Present the same guide links by task. No search script is required to browse them.
const topics = [
  ['video-playback', 'Video playback and HDR', ['6812821310']],
  ['video-size', 'Video size and GIFs', ['6769563339']],
  ['captions', 'Captions and subtitles', ['6770354079']],
  ['audio', 'Audio and voice memos', ['6769563659']],
  ['prints', 'Photo printing and DPI', ['6822865782']],
  ['grids', 'Photo grids and collages', ['6810266264']],
  ['formats', 'Photo formats and privacy', ['6816526877']],
  ['live-photos', 'Live Photos', ['6823122882']],
  ['camera', 'Selfies and camera effects', ['6778131414', '6779689980']],
  ['product-photos', 'Product photos', ['6839203184']],
  ['pdfs', 'PDF size and conversion', ['6769762323']],
  ['watermarks', 'PDF watermarks', ['6769761016']],
  ['screen-time', 'Screen time and app limits', ['6758529772']],
  ['other', 'More guides', []],
];

export function guideDirectory(html, articles, escape) {
  const groups = new Map(topics.map(([id]) => [id, []]));
  for (const article of articles) {
    const topic = topics.find(([, , ids]) => ids.includes(String(article.appId)));
    groups.get(topic?.[0] ?? 'other').push(article);
  }
  const visible = topics.filter(([id]) => groups.get(id).length);
  const links = visible.map(([id, title]) =>
    '<a href="#topic-' + id + '">' + escape(title) + '</a>').join('');
  const menu = '<nav aria-label="Browse guides by topic" id="guide-topics">' + links + '</nav>';
  const sections = visible.map(([id, title]) => {
    const list = groups.get(id).map(p =>
      '<li><a href="/' + escape(p.slug) + '/">' + escape(p.title) + '</a></li>').join('');
    return '<div class="guide-topic"><h2 id="topic-' + id + '">' + escape(title) +
      '</h2><ul>' + list + '</ul><a href="#guide-topics">Back to topics ↑</a></div>';
  }).join('');
  const head = '<link href="/assets/guide-topics.css" rel="stylesheet"/>';
  if (!html.includes('/assets/guide-topics.css')) html = html.replace('</head>', head + '</head>');
  html = html.replace(/<nav [^>]*id="guide-topics"[^>]*>[\s\S]*?<\/nav>/g, '')
    .replace(/<section data-structured-article-index(?:="")?>[\s\S]*?<\/section>/g, '');
  if (!html.includes('</header>') || !html.includes('</main>')) throw new Error('Missing guide directory landmarks');
  return html.replace('</header>', '</header>' + menu)
    .replace('</main>', '<section data-structured-article-index>' + sections + '</section></main>');
}

// A new article changes its directory and the page that links to it.
// Keep later edits and do not change dates when the same input is rebuilt.
export function updateGuideDates(xml, site, pages) {
  const dates = new Map();
  function record(path, date) {
    if (!date) return;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) throw new Error('Expected an ISO date for ' + path);
    if ((dates.get(path) || '') < date) dates.set(path, date);
  }
  for (const page of pages) {
    const url = site + '/' + page.slug + '/';
    record(url, page.reviewed);
    record(url, page.published);
    if (!page.published) continue;
    record(site + '/guides/', page.published);
    if (page.discoveryBacklink) record(site + '/' + page.discoveryBacklink.replace(/index\.html$/, ''), page.published);
  }
  return xml.replace(/<url>[\s\S]*?<\/url>/g, block => {
    const date = dates.get(block.match(/<loc>(.*?)<\/loc>/)?.[1]);
    if (!date) return block;
    const current = block.match(/<lastmod>(.*?)<\/lastmod>/)?.[1];
    if (current && current >= date) return block;
    const stamp = '<lastmod>' + date + '</lastmod>';
    return current ? block.replace(/<lastmod>.*?<\/lastmod>/, stamp) : block.replace('</loc>', '</loc>' + stamp);
  });
}
