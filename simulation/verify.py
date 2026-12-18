import json,csv,ezdxf,math
from pathlib import Path
for s in json.loads(Path('layouts.json').read_text()):
    w=s['w']
    d=ezdxf.readfile(f'output/{w}-montaz.dxf')
    assert not d.audit().errors and d.units==4
    sockets=[e.dxf.center for e in d.modelspace().query('CIRCLE[layer=="SOCKET"]')]
    tabs=[e.dxf.center for e in d.modelspace().query('CIRCLE[layer=="MOUNT"]')]
    rows=list(csv.DictReader(open(f'output/{w}-LED.csv')))
    assert len(rows)==len(sockets)==s['n'] and len(tabs)==18
    for row in rows:
        l=next(l for l in s['letters'] if l['k']==row['letter'])
        x,y=l['d'][int(row['index'])-1]
        xy=(x,s['H']-y)
        assert math.dist(xy,(float(row['x_mm']),float(row['y_mm'])))<.001
        assert min(math.dist(xy,(c.x,c.y)) for c in sockets)<.001
    print(w,len(rows),'LED',len(tabs),'tabs OK')
