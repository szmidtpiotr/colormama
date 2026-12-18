"""Ring diffusion bench. FreeCADCmd, millimetres."""
from pathlib import Path
import math
import FreeCAD as App, Part, MeshPart
V=App.Vector
root=Path(__file__).resolve().parent
(root/'stl').mkdir(exist_ok=True)
doc=App.newDocument('RingTest')
# Dimensions are in mm. Measure PCB back to LED face before final calibration.
led_height=3.0
depths=[1.5,2.5,3.5]
height=5.5
radius=24.0
draft=math.tan(math.radians(3))
bore=44
seat=49.2
def cylinder(d,h,z=0,x=0,y=0):
    return Part.makeCylinder(d/2,h,V(x,y,z))
def box(dx,dy,dz,x,y,z):
    return Part.makeBox(dx,dy,dz,V(x,y,z))
def save(name,shape,pos):
    shape=shape.removeSplitter()
    assert shape.isValid() and len(shape.Solids)==1, name
    mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.015,AngularDeflection=.09,Relative=False)
    assert mesh.isSolid(),name
    mesh.write(str(root/'stl'/(name+'.stl')))
    obj=doc.addObject('Part::Feature',name)
    obj.Label=name
    obj.Shape=shape
    obj.Placement=App.Placement(V(*pos),App.Rotation())
    print('OK',name,shape.BoundBox,flush=True)
    return shape
def digit(x,y,n):
    segments={'a':(0,6,3.6,.8),'b':(2.8,3,.8,3.8),'c':(2.8,0,.8,3.8),
              'd':(0,0,3.6,.8),'e':(0,0,.8,3.8),'f':(0,3,.8,3.8),'g':(0,3,3.6,.8)}
    parts=[]
    for key in {1:'bc',2:'abged',3:'abgcd',5:'afgcd'}[n]:
        dx,dy,w,h=segments[key]
        parts.append(Part.makeBox(w,h,.8,V(x+dx,y+dy,height-.5)))
    return parts[0].multiFuse(parts[1:]).removeSplitter()
tray=box(166,68,height,0,0,0)
tray=tray.makeFillet(4,[e for e in tray.Edges if e.BoundBox.ZLength>5])
samples=[]
for i,d in enumerate(depths):
    cx=29+i*54
    cavity=Part.makeCone(radius,radius+draft*(d+1),d+1,V(cx,39,height-d))
    sample=tray.common(cavity)
    top=radius+d*draft
    assert abs(sample.Volume-math.pi*d*(radius**2+radius*top+top**2)/3)<.001
    assert top<seat/2-.3
    print('VOLUME',d,round(sample.Volume/1000,3),flush=True)
    sample.translate(V(-cx,-39,d-height))
    samples.append(sample)
    tray=tray.cut(cavity)
    for mark in [digit(cx-5,3.2,int(d)),digit(cx+1.4,3.2,5),cylinder(1.2,.9,height-.5,cx,3.75)]:
        tray=tray.cut(mark)
    assert tray.isInside(V(cx,39,height-d-.01),1e-6,False)
    assert not tray.isInside(V(cx,39,height-d+.01),1e-6,False)
tray=save('Forma-3x48',tray,(0,0,0))
tray.exportStep(str(root/'Forma-3x48.step'))
# The rear solder pads rest over a recessed channel. The wires exit sideways.
base=cylinder(66,8).cut(cylinder(60.8,4,5))
for d in [20,24,28,32,36,40]:
    base=base.cut(cylinder(d+.5,1,4.65).cut(cylinder(d-.5,2,4.3)))
base=base.cut(box(57,10,9,-21,-5,1.5))
base=save('Podstawa',base,(32,110,0))
for i,gap in enumerate([12.5,26.5]):
    h=gap+led_height
    chamber=cylinder(60,h+1.3).cut(cylinder(bore,h+4,-1)).cut(cylinder(seat,3,h))
    for sign in (-1,1):
        chamber=chamber.cut(cylinder(16,3,h,sign*29,0))
    chamber=save('Komora-'+str(gap).replace('.','_'),chamber,(102+i*67,110,0))
    assembly=chamber.copy()
    assembly.translate(V(0,0,5))
    assert base.common(assembly).Volume<.001
    for sample in samples:
        lifted=sample.copy()
        lifted.translate(V(0,0,h))
        assert chamber.common(lifted).Volume<.001
        assert lifted.BoundBox.ZMin-led_height-gap<.001
    dummy=cylinder(40,led_height,5)
    assert assembly.common(dummy).Volume<.001
doc.recompute()
doc.saveAs(str(root/'Test-pierscienia.FCStd'))
print('COMPLETE',flush=True)
