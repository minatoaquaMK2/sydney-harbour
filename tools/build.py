#!/usr/bin/env python3
"""Build and syntax-check the standalone WebGL scene with no package downloads."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

class InlinePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside_script = False
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'script':
            self.inside_script = True
        for attr in ('src', 'srcset', 'poster'):
            if attr in attrs and not attrs[attr].startswith(('data:', '#')):
                raise ValueError(f'Non-inline asset: {tag} {attr}')
        if tag == 'link' and 'href' in attrs and not attrs['href'].startswith(('data:', '#')):
            raise ValueError('Non-inline link asset')

    def handle_endtag(self, tag):
        if tag == 'script':
            self.inside_script = False

    def handle_data(self, data):
        if self.inside_script:
            self.scripts.append(data)

def replace_once(source, marker, replacement):
    if source.count(marker) != 1:
        raise ValueError(f'Expected one occurrence of {marker!r}')
    return source.replace(marker, replacement, 1)

def build(out_dir):
    template = (ROOT / 'scene/template.html').read_bytes()
    player = (ROOT / 'music/player.js').read_bytes()
    music = b64encode((ROOT / 'music/harbour-bgm.mp3').read_bytes())
    chunk = b'<script>\n' + replace_once(player, b'__HARBOUR_MUSIC__', music) + b'</script>\n'
    html = replace_once(template, b'<!-- INSERT_ORIGINAL_SCORE -->', chunk)
    parser = InlinePage()
    parser.feed(html.decode('utf-8'))
    if len(parser.scripts) != 2 or b'#version 300 es' not in html or b'webgl2' not in html:
        raise ValueError('Expected a WebGL 2 scene and one inline audio player')
    with tempfile.TemporaryDirectory() as temp:
        for i, js in enumerate(parser.scripts):
            path = Path(temp) / f'inline-{i}.js'
            path.write_text(js, encoding='utf-8')
            subprocess.run(['node', '--check', str(path)], check=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ('index.html', 'sydney-harbour.html'):
        (out_dir / name).write_bytes(html)
    (out_dir / '.nojekyll').write_bytes(b'')
    print(f'Built {len(html):,} bytes; SHA-256 {sha256(html).hexdigest()}')

if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('--out', type=Path, default=ROOT / 'dist')
    build(args.parse_args().out)
