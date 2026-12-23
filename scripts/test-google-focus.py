"""Check the real build and exercise repair, rollback and IndexNow in isolation."""
import json
from pathlib import Path
import runpy
import tempfile
from unittest.mock import patch
from xml.etree import ElementTree as ET

import google_focus as focus

root = focus.ROOT
policy = json.loads((root / 'scripts/google-focus.json').read_text())
core = set(policy['core'])
stats = focus.apply(check=True)
assert stats['public'] == (35 if policy['enabled'] else stats['all_pages'])
assert b'page-inventory.xml' not in (root / 'robots.txt').read_bytes() + (root / 'llms.txt').read_bytes()
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder / 'scripts').mkdir()
    config = folder / 'scripts/google-focus.json'
    config.write_text(json.dumps(dict(policy, excluded={}, enabled=True)))
    public = folder / 'sitemap.xml'
    public.write_bytes(focus.xml([]))
    inventory = folder / focus.INVENTORY
    inventory.write_bytes(focus.xml([]))
    hidden = focus.SITE + 'example/'
    html = b'<html><head><title>Test</title></head><body>Unchanged</body></html>'
    for url in core | {hidden}:
        page = folder / url.removeprefix(focus.SITE) / 'index.html'
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_bytes(html)
    target = folder / 'example/index.html'
    assert focus.apply(folder)['google_only'] == 1
    assert target.read_bytes().count(focus.TAG) == 1
    assert focus.apply(folder, check=True)['updated'] == 0
    target.write_bytes(html)
    public.write_bytes(inventory.read_bytes())
    try:
        focus.apply(folder, check=True)
        raise AssertionError('Check accepted a stale build')
    except ValueError as exc:
        assert 'stale outputs' in str(exc)
    assert focus.apply(folder)['updated'] == 2
    assert {node.text for node in ET.parse(public).iterfind('.//{*}loc')} == core
    index = runpy.run_path(str(root / 'scripts/submit-indexnow.py'))['plan_urls']
    with patch.dict(index.__globals__, {
        'git': lambda *args: b'example/index.html\0',
        'catalog': lambda *args: {hidden},
        'git_pages': lambda _, rev, paths: {'example/index.html': html if rev == 'before' else target.read_bytes()}
    }):
        assert index('before', 'after', b'', None) == []
        target.write_bytes(target.read_bytes().replace(b'Unchanged', b'Changed'))
        assert index('before', 'after', b'', None) == [hidden]
    config.write_text(json.dumps(dict(policy, excluded={}, enabled=False)))
    assert focus.apply(folder)['public'] == 36
    assert target.read_bytes() == html.replace(b'Unchanged', b'Changed')
    assert public.read_bytes() == inventory.read_bytes()
    target.write_bytes(html.replace(b'</head>', b'<meta name="robots" content="noindex"></head>'))
    try:
        focus.apply(folder)
        raise AssertionError('Unexpected robots directive passed')
    except ValueError as exc:
        assert 'Unexpected robots' in str(exc)
print('PASS', stats)
