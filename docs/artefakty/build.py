"""Rebuild the generated data and pictures of the artifact pages in this folder.

Usage: python3 build.py PROJECT_FILES STL_DIR RENDER_DIR
PROJECT_FILES is the project's szyld/ folder, STL_DIR holds the current STL set,
RENDER_DIR holds one PNG per STL. Needs pillow and pdftoppm.
"""
import shutil, subprocess, sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
src, stl, png = map(Path, sys.argv[1:4])


mill = ROOT / 'frezowanie'
# rysunek-sklejka.json is not rebuilt here: its frame outlines are not in the DXF.
for dxf in (src / 'cnc/sklejka').glob('*.dxf'):
    shutil.copy(dxf, mill / f'{dxf.name}.txt')
pdf = src / 'cnc/szablon-do-pilnika-A4.pdf'
shutil.copy(pdf, mill / pdf.name)
subprocess.run(['pdftoppm', '-r', '130', '-png', pdf, mill / 'pilnik'], check=True)
for p in mill.glob('pilnik-*.png'):
    im = Image.open(p)
    im.quantize(64).save(p, optimize=True)

prints = ROOT / 'druk'
for p in png.glob('*.png'):
    if p.stem in ('A9-Ramka', 'A9-Pokrywa'):
        continue  # already printed from the older set
    Image.open(p).quantize(96).save(prints / p.name, optimize=True)
    shutil.copy(stl / f'{p.stem}.stl', prints)

shot = Image.open(src / 'glassshard/panel-szyldu.png').convert('RGB')
for name, x, h in (('rysowanie', 0, 716), ('litera', 410, 890), ('proba', 820, 850)):
    shot.crop((x, 0, x + 400, h)).save(ROOT / 'panel' / f'{name}.png', optimize=True)
