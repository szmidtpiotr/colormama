import ezdxf,shapely as s,numpy as np,math
from shapely import affinity as af
from pathlib import Path
src=Path('../vector/Colormama-600mm.dxf')
letters={}
for e in ezdxf.readfile(src).modelspace():
 k=e.dxf.layer; p=s.Polygon(e.get_points('xy'))
 letters[k]=letters.get(k,s.Polygon())^p
import cv2 as cv,cairosvg
from shapely import Point
out=Path('output');out.mkdir(exist_ok=True)
def place(p,r,sep):
 x,y,X,Y=p.bounds
 z=7
 img=np.zeros((math.ceil((Y-y)*z)+20,math.ceil((X-x)*z)+20),np.uint8)
 cv.fillPoly(img,[np.rint((np.array(l.coords)-[x,y])*z+10).astype('int32') for l in [p.exterior,*p.interiors]],255)
 pts=(np.argwhere(cv.ximgproc.thinning(img)>0)[:,::-1]-10)/z+[x,y]
 pts=pts[s.contains_xy(p.buffer(-r-.04,quad_segs=32),*pts.T)]
 D=np.linalg.norm(pts[:,None]-pts[None,:],axis=2)
 best=[];score=1000
 for start in range(0,len(pts),max(1,len(pts)//80)):
  ids=[start];dist=D[start].copy()
  while dist.max()>=sep:
   valid=np.flatnonzero(dist>=sep)
   j=valid[np.argmin(D[ids[-1],valid]+.25*dist[valid])]
   ids.append(j);dist=np.minimum(dist,D[j])
  cost=dist.max()+.9*dist.mean()-.12*len(ids)
  if cost<score:score=cost;best=pts[ids]
 return best
import json,base64,csv
def path(p):
 return ''.join('M'+'L'.join(f'{x:.3f},{y:.3f}' for x,y in list(r.coords)[:-1])+'Z' for r in [p.exterior,*p.interiors])
def ring(p):
 return s.Polygon(p.exterior)
def layout(w):
 h=round(62.729124*w/600,3);H={700:180,800:190,1100:220}[w]
 doc=ezdxf.new('R2010',units=4);m=doc.modelspace()
 for name,c in [('BOARD',8),('LETTER',7),('FLANGE',4),('CHAMBER',3),('SOCKET',1),('MOUNT',6),('INSERT',5)]:doc.layers.add(name,color=c)
 def poly(p,layer):
  for r in [p.exterior,*p.interiors]:m.add_lwpolyline([(a,H-b) for a,b in list(r.coords)[:-1]],close=True,dxfattribs={'layer':layer})
 poly(s.box(0,0,w+100,H),'BOARD')
 cases=[];cache={};data=[];rows=[]
 for k,orig in letters.items():
  g=af.translate(af.scale(orig,w/600,-w/600,origin=(0,0)),50,(H+h)/2)
  x,y,X,Y=g.bounds
  if w==1100:
   d=ezdxf.readfile('../led-fit/Colormama-1100mm-uklad.dxf')
   pts=np.array([(e.dxf.center.x+50,(H+h)/2-e.dxf.center.y) for e in d.modelspace().query('CIRCLE')])
   pts=pts[s.contains_xy(g,*pts.T)]
  else:
   if k[0] not in cache:cache[k[0]]=place(g,3.9,12)-[x,y]
   pts=cache[k[0]]+[x,y]
  insert=g.buffer(-.3) if w==1100 else None
  inner=ring(g.buffer(2.4));outer=ring(g.buffer(4.0))
  tabs=[];bounds=outer.bounds
  flange=outer
  for sign in [-1,1]:
   ty=bounds[1 if sign<0 else 3]
   coords=np.array(outer.exterior.coords)
   candidates=coords[np.abs(coords[:,1]-ty)<.4,0]
   tx=min(candidates,key=lambda n:abs(n-(x+X)/2))
   tx=max(x+3,min(tx,X-3))
   cy=ty+sign*8
   tab=Point(tx,cy).buffer(6.5).union(s.box(tx-5,min(ty-sign*4,cy),tx+5,max(ty-sign*4,cy)))
   flange=flange.union(tab)
   tabs.append([tx,cy])
   assert flange.contains(Point(tx,cy).buffer(5.9)) and inner.distance(Point(tx,cy))>6
   m.add_circle((tx,H-cy),1.7,dxfattribs={'layer':'MOUNT'})
  assert flange.geom_type=='Polygon' and s.box(5,5,w+95,H-5).contains(flange)
  cases.append(flange)
  for geo,l in [(g,'LETTER'),(flange,'FLANGE'),(inner,'CHAMBER'),(insert,'INSERT')]:
   if geo is not None:poly(geo,l)
  # Follow the nearest unused point along each stroke, starting at an end.
  rem=list(map(tuple,pts));seq=[]
  start={'C':(X,y),'O':((x+X)/2,y),'L':(x,y),'R':(x,Y),'A':(x,Y),'M':(x,Y)}[k[0]]
  while rem:
   a=min(rem,key=lambda z:math.dist(z,start));rem.remove(a);seq.append(a);start=a
  for j,(a,b) in enumerate(seq):
   pt=Point(a,b)
   assert g.contains(pt) and pt.distance(g.boundary)>3.89
   assert (insert if insert is not None else inner).contains(pt.buffer(5.25))
   if insert is not None:assert pt.distance(insert.boundary)>=6.44
   m.add_circle((a,H-b),5.25,dxfattribs={'layer':'SOCKET'})
   rows.append([k,j+1,round(a,3),round(H-b,3)])
  data.append(dict(k=k,p=path(g),c=path(inner),f=path(flange),r=path(outer),z=path(insert) if insert is not None else '',t=tabs,d=seq,b=[x,y,X,Y]))
 gap=min(a.distance(b) for i,a in enumerate(cases) for b in cases[i+1:])
 pitch=min(math.dist(a[2:],b[2:]) for i,a in enumerate(rows) for b in rows[i+1:])
 print(w,len(rows),[len(r['d']) for r in data],gap,pitch,flush=True)
 assert gap>1 and pitch>=11.998
 doc.saveas(out/f'{w}-montaz.dxf')
 with open(out/f'{w}-LED.csv','w') as f:
  wr=csv.writer(f);wr.writerow(['letter','index','x_mm','y_mm']);wr.writerows(rows)
 return dict(w=w,h=h,H=H,W=w+100,letters=data,gap=round(gap,2),n=len(rows))
