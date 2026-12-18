"""Generate nominal 2-D front profiles, validate exported curves and plot finishing templates."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,json,math
import shapely as s
from shapely import affinity
import ezdxf
from ezdxf.path import make_path
import cairosvg
from geometry import load
from itertools import chain
from ezdxf.math import Vec2

OUT=Path('cutting')
names=['C1','O2','L3','O4','R5','M6','A7','M8','A9']
models=json.loads(Path('cad/profiles.json').read_text())
def rounded(p,r):
    core=p.buffer(-r,quad_segs=48)
    assert core.geom_type=='Polygon' and len(core.interiors)==len(p.interiors)
    return core.buffer(r,quad_segs=48)

def segments(ring,r):
    # Collapse consecutive chords of a convex fillet to a circular DXF bulge.
    pts=[Vec2(v) for v in ring.coords][:-1]
    if not r:return [(v.x,v.y,0) for v in pts]
    start=max(range(len(pts)),key=lambda i:pts[i].distance(pts[i-1]))
    pts=pts[start:]+pts[:start]
    i=0
    while i<len(pts)-1:
        if pts[i].distance(pts[i+1])<.0005:pts.pop(i+1)
        else:i+=1
    pts.append(pts[0])
    out=[]
    i=0
    while i<len(pts)-1:
        a,b=pts[i:i+2]
        step=b-a
        j=i+1;bulge=0
        if step.magnitude<.11:
            center=a.lerp(b)-step.orthogonal().normalize(math.sqrt(r*r-step.magnitude**2/4))
            while j+1<len(pts) and abs(pts[j+1].distance(center)-r)<.00001 and pts[j+1].distance(pts[j])<.11:
                j+=1
            if j>i+1:
                angle=2*math.asin(min(1,a.distance(pts[j])/(2*r)))
                bulge=-math.tan(angle/4)
        out.append((a.x,a.y,bulge));i=j
    return out

def export(file,source,dia):
    r=dia/2+.15 if dia else 0
    doc=ezdxf.new('R2010',units=4)
    doc.layers.add('CUT',color=7)
    m=doc.modelspace()
    paths=[]
    for p in source:
        q=s.orient_polygons(rounded(p,r) if r else p,exterior_cw=True)
        for ring in [*q.interiors,q.exterior]:
            paths.append((segments(ring,r),ring==q.exterior))
    # Emit small enclosed contours first. CAM must still set its own operation order.
    for seq,outer in sorted(paths,key=lambda v:v[1]):
        m.add_lwpolyline(seq,format='xyb',close=True,dxfattribs={'layer':'CUT'})
    doc.saveas(file)
    doc=ezdxf.readfile(file)
    assert doc.units==4 and not doc.audit().errors
    polygons=[]
    for e in doc.modelspace():
        assert e.dxftype()=='LWPOLYLINE' and e.closed and e.dxf.layer=='CUT'
        ring=s.Polygon([(v.x,v.y) for v in make_path(e).flattening(.0006,segments=8)])
        assert ring.is_valid and not ring.is_empty
        polygons.append(ring)
    assert len(polygons)==17
    cuts=[]
    for q,p in zip(polygons[8:],source):
        for inner in polygons[:8]:
            if q.contains(inner):q=q-inner
        assert q.is_valid and len(q.interiors)==len(p.interiors)
        expected=rounded(p,r) if r else p
        assert expected.boundary.hausdorff_distance(q.boundary)<.005
        if dia:
            re=rounded(q,dia/2)
            assert q.boundary.hausdorff_distance(re.boundary)<.008
        cuts.append(q)
    assert sum(len(c.interiors) for c in cuts)==8 and s.MultiPolygon(cuts).is_valid
    return cuts

def svgpath(poly):
    return ''.join('M'+'L'.join(f'{x:.4f},{y:.4f}' for x,y in ring.coords)+'Z' for ring in [poly.exterior,*poly.interiors])

def page(w,i,p,variants,model):
    label=names[i]
    x,y,X,Y=p.bounds
    tx,ty=105-(X+x)/2,131+(y+Y)/2
    pieces=['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">']
    def text(x,y,msg,size=4,c='#153345'):
        pieces.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{size}" fill="{c}">{msg}</text>')
    text(15,17,'COLORMAMA    /    FRONT    /    SKALA 1:1',4,'#08776e')
    text(15,30,f'{label}    •    napis {w} mm',8)
    text(15,40,'Czarna linia to docelowy kształt po obróbce. Kolor pokazuje nadmiar drewna.',3.7)
    text(15,48,'Pomarańczowy obszar zostaje po Ø4. Ciemniejsza część zostaje też po Ø3.',3.7)
    pieces.append(f'<g transform="translate({tx} {ty}) scale(1 -1)" fill-rule="evenodd">')
    for poly,fill in [(p,'#ba4724'),(variants[3],'#ffb251'),(variants[4],'#dce9ec')]:
        pieces.append(f'<path d="{svgpath(poly)}" fill="{fill}"/>')
    pieces.append(f'<path d="{svgpath(p)}" fill="none" stroke="#1b2b30" stroke-width=".15"/>')
    ins=None
    if model['insert']:
        ins=affinity.translate(s.Polygon(model['insert'][0],model['insert'][1:]),model['x'],model['y'])
        assert p.contains(ins)
    for part in s.get_parts(p-variants[4]):
        if part.area<.015: continue
        a,b=part.centroid.coords[0]
        hit=[d for d in (3,4) if ins is not None and (part.intersection(ins)-variants[d]).area>.0001]
        color='#03776c' if not hit else '#ba262a'
        pieces.append(f'<circle cx="{a}" cy="{b}" r="3.1" fill="none" stroke="{color}" stroke-width=".38"/>')
        if hit:
            pieces.append(f'<text transform="translate({a+2} {b+3}) scale(1 -1)" font-family="DejaVu Sans" font-size="2.9" fill="{color}">{"/".join(map(str,hit))}</text>')
    pieces.append('</g>')
    text(15,212,'Zielone kółka   /   poprawki dla wyglądu',4.3,'#03776c')
    if ins is not None:
        text(15,221,'Czerwone kółka   /   kolizja z wkładką. Cyfry podają średnicę frezu.',4.1,'#ba262a')
    else:
        text(15,221,'Obudowa opiera się na tyle deski. Nie wchodzi w otwór litery.')
    text(15,233,'Maksymalna różnica konturu względem oryginału, w przybliżeniu')
    text(15,242,'      '.join(f'Ø{d} mm    {p.boundary.hausdorff_distance(variants[d].boundary):.2f} mm' for d in [3,4]).replace('.',','),4.6)
    text(15,253,'Porównaj z wydrukiem od frontu. Zbieraj drewno tylko do czarnej linii.',3.8)
    text(15,261,'Drukuj bez skalowania. Sprawdź odcinek kontrolny przed użyciem.',3.8)
    pieces.append('<path d="M15 270v6m0 -3h100m0 -3v6" stroke="black" stroke-width=".2"/>')
    text(119,274,'100 mm')
    return ''.join(pieces)+'</svg>'

for w in [700,800,1100]:
    directory=OUT/str(w)
    directory.mkdir(exist_ok=True)
    source=load(w)
    assert len(source)==9
    cuts={}
    for d in [0,3,4]:
        file=directory/(f'Colormama-{w}-'+(f'CNC-D{d}' if d else 'laser')+'.dxf')
        shapes=export(file,source,d)
        cuts[d]=shapes
        margin=100
        for g,l in zip(shapes,models[str(w)]):
            for x,y in l['leds']:
                c=s.Point(l['x']+x,l['y']+y)
                assert g.contains(c)
                margin=min(margin,g.boundary.distance(c))
        assert margin>math.sqrt(12.5)
        print(file,round(margin,2),round(max(g.boundary.hausdorff_distance(p.boundary) for g,p in zip(shapes,source)),3),flush=True)
    with TemporaryDirectory() as tmp:
        files=[]
        for i,p in enumerate(source):
            f=f'{tmp}/{i}.pdf'
            cairosvg.svg2pdf(bytestring=page(w,i,p,{d:cuts[d][i] for d in [3,4]},models[str(w)][i]).encode(),write_to=f)
            files.append(f)
        subprocess.run(['pdfunite',*files,str(directory/f'Colormama-{w}-pilnik-A4.pdf')],check=True)
