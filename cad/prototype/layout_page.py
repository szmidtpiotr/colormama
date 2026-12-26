"""Build the solder-side LED layout page: python layout_page.py layout_page.html uklad-diod.html"""
import json,math,sys
import frames as f
G=[['C1','O2','L3'],['O4','R5'],['M6','A7'],['M8','A9']]
L=f.read_letters();out={}
left=min(l['origin'][0] for l in L.values());right=max(l['origin'][0]+l['shell'].bounds[2] for l in L.values());top=max(l['origin'][1]+l['shell'].bounds[3] for l in L.values())
for n,l in L.items():
    r=f.layout(l);w,h=l['shell'].bounds[2:]
    d=lambda g:''.join('M'+'L'.join(f'{w-x:.1f},{h-y:.1f}' for x,y in q.simplify(.05).coords)+'Z' for p in f.polygons(g) for q in[p.exterior,*p.interiors])
    pt=lambda x,y:[round(w-x,2),round(h-y,2)]
    pads=[[[net,*pt(g.centroid.x,g.centroid.y)] for net,_,g in f.pads(p,a)] for p,a in zip(l['leds'],r['angles'])]
    wires=[[[k,*pt(*q.coords[0]),*pt(*q.coords[1])] for k,q in v.items()] for v in f.wires(l['leds'],r['angles'])]
    seats=[]
    for pl,t in zip(r['plug']['places'],('IN','OUT')):
        spots=[(pl[0]+e*math.cos(math.radians(b)),pl[1]+e*math.sin(math.radians(b))) for e in range(0,40,2) for b in range(0,360,15)]
        q=next(p for p in spots if all(abs(p[0]-x)>9.5 or abs(p[1]-y)>7 for x,y in l['leds']) and all(math.dist(p,(x,y))>9 for x,y,_ in l['mounts']))
        plus=f.placed(f.Point(2.5,0),pl[:2],pl[2])
        seats.append(dict(t=t,at=pt(*pl[:2]),lab=pt(*q),turn=round(pl[2]%180,1),plus=pt(plus.x,plus.y)))
    g=next(g for g in G if n in g);i=g.index(n)
    out[n]=dict(w=round(w,1),h=round(h,1),x=round(right-l['origin'][0]-w,1),y=round(top-l['origin'][1]-h,1),body=d(l['shell'].difference(r['holes'])),light=d(r['stroke']),
        leds=[[*pt(*p),round(180-a,1)] for p,a in zip(l['leds'],r['angles'])],pads=pads,wires=wires,seats=seats,
        g=G.index(g),src=g[i-1] if i else '',dst=g[i+1] if i+1<len(g) else '',first=1+sum(len(L[k]['leds']) for k in g[:i]))
t=open(sys.argv[1]).read().replace('/*DATA*/null',json.dumps(dict(W=round(right-left,1),H=round(top-min(l['origin'][1] for l in L.values()),1),L=out),separators=(',',':')))
open(sys.argv[2],'w').write(t);print(len(t))
