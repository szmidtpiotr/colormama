"""Rebuild the generated data and pictures of the artifact pages in this folder.

Usage: python3 build.py PROJECT_FILES STL_DIR RENDER_DIR
PROJECT_FILES is the project's szyld/ folder, STL_DIR holds the current STL set,
RENDER_DIR holds one PNG per STL. Needs ezdxf, pillow and pdftoppm.
"""
import json, shutil, subprocess, sys
from pathlib import Path

import ezdxf
from ezdxf.path import make_path
from PIL import Image

ROOT = Path(__file__).parent
src, stl, png = map(Path, sys.argv[1:4])


def drawing(path):
    out = {'LITERY': '', 'SRODKI': '', 'WKRETY': []}
    for e in ezdxf.readfile(path).modelspace():
        layer = e.dxf.layer
        if e.dxftype() == 'CIRCLE':
            out[layer].append([round(e.dxf.center.x, 1), round(-e.dxf.center.y, 1)])
        elif e.dxftype() == 'LWPOLYLINE' and layer in out:
            pts = [f'{v.x:.2f} {-v.y:.2f}' for v in make_path(e).flattening(.05)]
            out[layer] += 'M' + 'L'.join(pts) + 'Z'
    return out


mill = ROOT / 'frezowanie'
data = {}
for side in ('FRONT', 'TYL'):
    name = f'COLORMAMA-800-{side}.dxf'
    data[side] = drawing(src / 'cnc' / name)
    shutil.copy(src / 'cnc' / name, mill / f'{name}.txt')
(mill / 'rysunek.json').write_text(json.dumps(data, separators=(',', ':')))
pdf = src / 'cnc/szablon-do-pilnika-A4.pdf'
shutil.copy(pdf, mill / pdf.name)
subprocess.run(['pdftoppm', '-r', '130', '-png', pdf, mill / 'pilnik'], check=True)
for p in mill.glob('pilnik-*.png'):
    im = Image.open(p)
    im.quantize(64).save(p, optimize=True)
Image.open(src / 'deska-warianty.png').convert('RGB').crop((110, 100, 2130, 835)).save(mill / 'deska.jpg', quality=86)

prints = ROOT / 'druk'
for p in png.glob('*.png'):
    if p.stem in ('A9-Ramka', 'A9-Pokrywa'):
        continue  # already printed from the older set
    Image.open(p).quantize(96).save(prints / p.name, optimize=True)
    shutil.copy(stl / f'{p.stem}.stl', prints)

shot = Image.open(src / 'glassshard/panel-szyldu.png').convert('RGB')
for name, x, h in (('rysowanie', 0, 716), ('litera', 410, 890), ('proba', 820, 850)):
    shot.crop((x, 0, x + 400, h)).save(ROOT / 'panel' / f'{name}.png', optimize=True)
