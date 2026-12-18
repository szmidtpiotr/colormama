"""Rebuild standalone HTML and the public copy without deploying it."""
import base64
import hashlib
from pathlib import Path
import re
import shutil

root = Path(__file__).resolve().parents[1]
offline = root / 'visualization'
public = root / 'web/public'
for name in ['Colormama', 'Colormama-LED']:
    page = (root / 'src' / (name + '.html')).read_text()
    for key, asset in [('WOODDATA', 'wood.jpg'), ('LOGODATA', 'logo.png')]:
        assert page.count(key) == 1
        page = page.replace(key, base64.b64encode((root / 'assets' / asset).read_bytes()).decode())
    (offline / (name + '.html')).write_text(page)

simulation = root / 'simulation/output'
site = (simulation / 'Colormama-symulacja.html').read_text()
(public / 'index.html').write_text(site)
shutil.copyfile(simulation / 'Colormama-porownanie.mp4', public / 'film.mp4')
shutil.copyfile(offline / 'Porownanie.jpg', public / 'porownanie.jpg')
script, = re.findall(r'<script>(.*?)</script>', site, re.S)
digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
config = root / 'web/Caddyfile'
text, count = re.subn(r"script-src 'sha256-[^']+'", f"script-src 'sha256-{digest}'", config.read_text())
assert count == 1
config.write_text(text)
