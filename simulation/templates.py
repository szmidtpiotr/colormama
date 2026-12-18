import json, subprocess, tempfile
from pathlib import Path
import cairosvg

def label(x,y,size,msg):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{size}" fill="#19383a">{msg}</text>'

for s in json.loads(Path('layouts.json').read_text()):
    w=s['w']
    with tempfile.TemporaryDirectory() as folder:
        files=[]
        for l in s['letters']:
            x,y,X,Y=l['b']
            svg='<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">'
            svg+=label(16,19,4,'COLORMAMA    /    MONTAŻ LED    /    1:1')
            svg+=label(16,33,8,f"{l['k']}   ·   napis {w} mm   ·   {len(l['d'])} LED")
            svg+=label(16,43,4,f"Deska {s['W']} × {s['H']} × 25 mm    /    Widok od tyłu")
            svg+=f'<g transform="translate({105+(x+X)/2} {141-(y+Y)/2}) scale(-1 1)" fill="none" stroke-width=".28">'
            for key,color in [('f','#112932'),('c','#238781'),('p','#b16220'),('z','#8771b0')]:
                if l[key]:svg+=f'<path d="{l[key]}" stroke="{color}"/>'
            for a,b in l['t']:
                svg+=f'<circle cx="{a}" cy="{b}" r="1.7" stroke="black"/><path d="M{a-3} {b}h6M{a} {b-3}v6" stroke="black"/>'
            for i,(a,b) in enumerate(l['d']):
                svg+=f'<circle cx="{a}" cy="{b}" r="5.25" stroke="#234a52"/><g transform="translate({a} {b}) scale(-1 1)" text-anchor="middle">'+label(0,1.15,3.2,i+1)+'</g>'
            svg+='</g>'
            svg+=label(16,234,4,'Gniazdo Ø10,5 mm   /   uszka z otworami Ø3,4 mm')
            svg+=label(16,244,3.8,'Brązowy kontur wyznacza wycięcie w drewnie, zielony wnętrze komory.')
            svg+=label(16,252,3.8,'Fioletowy kontur oznacza wkładkę.' if w==1100 else 'Kołnierz opiera się o tylną powierzchnię deski.')
            svg+=label(16,262,3.8,'Drukuj w skali 100% bez dopasowania. Sprawdź odcinek kontrolny.')
            svg+='<path d="M16 270v6m0 -3h100m0 -3v6" stroke="black" stroke-width=".25"/>'+label(120,274,4,'100 mm')+'</svg>'
            dest=Path(folder)/(l['k']+'.pdf')
            cairosvg.svg2pdf(bytestring=svg.encode(),write_to=str(dest))
            files.append(str(dest))
        subprocess.run(['pdfunite',*files,f'output/{w}-szablony-A4.pdf'],check=True)
