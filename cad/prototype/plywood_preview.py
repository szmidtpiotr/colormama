"""Preview of the plywood drawings: cnc/sklejka/podglad.png and the data for the milling page.

Run: python3 plywood_preview.py STL_DIR rysunek-sklejka.json
"""
import json
import sys

import check_plywood as c, frames as f
from shapely.affinity import scale
from shapely.ops import unary_union
def path(g,flip):
    d=''
    for p in f.polygons(g):
        for r in (p.exterior,*p.interiors):
            d+='M'+'L'.join(f'{(-x if flip else x):.2f} {-y:.2f}' for x,y in r.simplify(.02).coords[:-1])+'Z'
    return d
W,H=c.ply.BOARD
cut,seat=c.cut,c.seat
shell=unary_union([c.translate(l['shell'],l['origin'][0]-c.cx,l['origin'][1]-c.cy) for l in f.read_letters().values()])
isl=unary_union([c.mirror(p) for p in c.base['SRODKI']]); out=unary_union([c.mirror(p) for p in c.base['LITERY']])
M=[[round(-p.x,2),round(-p.y,2)] for p in c.marks]
json.dump(dict(LITERY=path(out,1),SRODKI=path(isl,1),GNIAZDA=path(seat,1),RAMKI=path(shell,1),FRONT=path(cut,0),ZNACZNIKI=M,W=W,H=H),open(sys.argv[2],'w'))
t='font-family="DejaVu Sans" font-size="13" fill="#223"'
g=lambda y:f'<g transform="translate(500 {y})">'
b=f'<rect x="{-W/2}" y="{-H/2}" width="{W}" height="{H}"'
cols=['#e0457b','#f08a24','#e8c21a','#4fb052','#22a6a1','#2f7fd6','#6a57d0','#b04bc4','#e0457b']
let=sorted(f.polygons(cut),key=lambda p:p.bounds[0])
s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 545" width="2000" height="1090"><rect width="1000" height="545" fill="#fff"/>
<text x="40" y="24" {t}>Widok od przodu: rant 60 mm z każdej strony, całość {W} × {H} mm</text>
{g(140)}{b} fill="#e6cfa3" stroke="#a98a55"/>'''+''.join(f'<path d="{path(p,0)}" fill="{k}" fill-rule="evenodd"/>' for p,k in zip(let,cols))+f'''</g>
<text x="40" y="286" {t}>Plik DXF, widok od tyłu (w lustrze)</text>
{g(400)}{b} fill="none" stroke="#e07000" stroke-width="2"/><path d="{path(shell,1)}" fill="#000" fill-opacity=".07" stroke="#aaa" stroke-width=".6" stroke-dasharray="4 3"/><path d="{path(out,1)}" fill="none" stroke="#c2281c" stroke-width="1.6"/><path d="{path(isl,1)}" fill="none" stroke="#2257c4" stroke-width="1.6"/>'''+''.join(f'<circle cx="{x}" cy="{y}" r="2" fill="#157a3a"/>' for x,y in M)+f'''</g>
<text x="40" y="528" {t}><tspan fill="#c2281c">LITERY wewnątrz linii</tspan>  <tspan fill="#2257c4">SRODKI na zewnątrz</tspan>  <tspan fill="#157a3a">ZNACZNIKI wkrętów</tspan>  <tspan fill="#e07000">OBRYS na zewnątrz</tspan>  <tspan fill="#888">ramki (tylko podgląd)</tspan></text></svg>'''
import cairosvg;cairosvg.svg2png(s.encode(),write_to='cnc/sklejka/podglad.png')
