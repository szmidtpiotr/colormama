import ezdxf,json
from shapely import Polygon, Point
from pathlib import Path
base=Path(__file__).resolve().parent
models={}
for w in (800,700,1100):
    d=ezdxf.readfile(base.parent/f'simulation/output/{w}-montaz.dxf')
    entities=list(d.modelspace())
    panels=[]
    for e in entities:
        if e.dxf.layer=='FLANGE':
            panels.append(dict(shell=Polygon(e.get_points('xy')),insert=[]))
        if e.dxf.layer=='CHAMBER':
            panels[-1]['inner']=Polygon(e.get_points('xy'))
        if e.dxf.layer=='INSERT':
            panels[-1]['insert'].append(Polygon(e.get_points('xy')))
    models[w]=[]
    for k,l in enumerate(panels):
        name='COLORMAMA'[k]+str(k+1)
        p=l['shell']
        x,y,X,Y=p.bounds
        def points(g):
            return [[round(a-x,4),round(b-y,4)] for a,b in list(g.simplify(.05).exterior.coords)[:-1]]
        def circles(layer):
            return [[round(a-x,4),round(b-y,4)] for a,b in [tuple(e.dxf.center)[:2] for e in entities if e.dxf.layer==layer] if p.contains(Point(a,b))]
        holes=circles('MOUNT')
        leds=circles('SOCKET')
        assert len(holes)==2
        models[w].append(dict(name=name,x=x,y=y,shell=points(p),inner=points(l['inner']),insert=[points(i) for i in l['insert']],ears=holes,leds=leds))
    print(w,sum(len(l['leds']) for l in models[w]))
(base/'profiles.json').write_text(json.dumps(models,separators=(',',':')))
