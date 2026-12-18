"""Stepped, closed-bottom resin casting tray. Dimensions in mm."""
from pathlib import Path
import math
import FreeCAD as App, Part, MeshPart
V=App.Vector
root=Path(__file__).resolve().parent
(root/'stl').mkdir(exist_ok=True)
depths=[1.5,2.5,3.5]
height=5.5
length,width=72,16
draft=math.tan(math.radians(3))
def rectangle(cx,cy,z,extra):
    a=length/2+extra
    b=width/2+extra
    pts=[V(cx+a*i,cy+b*j,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
    return Part.makePolygon(pts)
def digit(x,y,n):
    segments={'a':(0,6,3.6,.8),'b':(2.8,3,.8,3.8),'c':(2.8,0,.8,3.8),
              'd':(0,0,3.6,.8),'e':(0,0,.8,3.8),'f':(0,3,.8,3.8),'g':(0,3,3.6,.8)}
    parts=[]
    for key in {1:'bc',2:'abged',3:'abgcd',5:'afgcd'}[n]:
        dx,dy,w,h=segments[key]
        parts.append(Part.makeBox(w,h,.8,V(x+dx,y+dy,height-.5)))
    return parts[0].multiFuse(parts[1:]).removeSplitter()
tray=Part.makeBox(94,68,height)
tray=tray.makeFillet(3,[e for e in tray.Edges if e.BoundBox.ZLength>5])
for i,d in enumerate(depths):
    cy=55-21*i
    cavity=Part.makeLoft([rectangle(54,cy,height-d,0),rectangle(54,cy,height+1,draft*(d+1))],True,True)
    removed=tray.common(cavity).Volume
    expected=length*width*d+(length+width)*draft*d*d+4*draft*draft*d**3/3
    assert abs(removed-expected)<.001
    tray=tray.cut(cavity)
    for mark in [digit(3,cy-3.4,int(d)),digit(9.4,cy-3.4,5),Part.makeCylinder(.6,.9,V(8,cy-2.85,height-.5))]:
        tray=tray.cut(mark)
    assert tray.isInside(V(54,cy,height-d-.01),1e-6,False)
    assert not tray.isInside(V(54,cy,height-d+.01),1e-6,False)
    print('DEPTH',d,'mL',round(removed/1000,3),flush=True)
tray=tray.removeSplitter()
assert tray.isValid() and len(tray.Solids)==1
mesh=MeshPart.meshFromShape(Shape=tray,LinearDeflection=.015,AngularDeflection=.1,Relative=False)
assert mesh.isSolid()
mesh.write(str(root/'stl'/'Forma-1_5-2_5-3_5.stl'))
tray.exportStep(str(root/'Forma.step'))
doc=App.newDocument('Forma')
obj=doc.addObject('Part::Feature','Forma')
obj.Shape=tray
doc.recompute()
doc.saveAs(str(root/'Forma.FCStd'))
print('COMPLETE',flush=True)
