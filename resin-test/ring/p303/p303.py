"""Parametric P303 optical bench. Execute with FreeCADCmd."""
from pathlib import Path
import math
import FreeCAD as App, Part, MeshPart
V=App.Vector
root=Path(__file__).resolve().parent
(root/'stl').mkdir(exist_ok=True)
doc=App.newDocument('P303')
# Measurements in mm
od,id_pcb,pcd,led_z=30,15,24,3
height=5.5
draft=math.tan(math.radians(3))
bore,core,seat=36,12,40.2
fin=1.2
plug=8
def cylinder(d,h,z=0,x=0,y=0):
    return Part.makeCylinder(d/2,h,V(x,y,z))
def box(dx,dy,dz,x,y,z):
    return Part.makeBox(dx,dy,dz,V(x,y,z))
def turn(s,a):
    s.rotate(V(),V(0,0,1),a)
    return s
def save(name,shape,pos,flip=False):
    solid=shape.removeSplitter()
    assert solid.isValid() and len(solid.Solids)==1 and solid.Volume>0,name
    print_part=solid.copy()
    if flip:
        print_part.rotate(V(),V(1,0,0),180)
        print_part.translate(V(0,0,-print_part.BoundBox.ZMin))
    mesh=MeshPart.meshFromShape(Shape=print_part,LinearDeflection=.015,AngularDeflection=.09,Relative=False)
    assert mesh.isSolid(),name
    mesh.write(str(root/'stl'/(name+'.stl')))
    obj=doc.addObject('Part::Feature',name)
    obj.Label=name
    obj.Shape=solid
    obj.Placement=App.Placement(V(*pos),App.Rotation())
    print('OK',name,round(solid.BoundBox.ZLength,2),flush=True)
    return solid
def digit(x,y,n):
    segments={'a':(0,6,3.6,.8),'b':(2.8,3,.8,3.8),'c':(2.8,0,.8,3.8),
              'd':(0,0,3.6,.8),'e':(0,0,.8,3.8),'f':(0,3,.8,3.8),'g':(0,3,3.6,.8)}
    parts=[]
    for key in {1:'bc',2:'abged',3:'abgcd',5:'afgcd'}[n]:
        dx,dy,w,h=segments[key]
        parts.append(Part.makeBox(w,h,.8,V(x+dx,y+dy,height-.5)))
    return parts[0].multiFuse(parts[1:]).removeSplitter()
tray=box(142,60,height,0,0,0)
tray=tray.makeFillet(4,[e for e in tray.Edges if e.BoundBox.ZLength>5])
samples=[]
for i,d in enumerate([1.5,2.5,3.5]):
    cx=25+i*46
    bottom=V(cx,34,height-d)
    ro,ri=19.5,6.6
    cavity=Part.makeCone(ro,ro+draft*(d+1),d+1,bottom).cut(Part.makeCone(ri,ri-draft*(d+1),d+1,bottom))
    sample=tray.common(cavity)
    expected=math.pi*(ro+ri)*d*(ro-ri+draft*d)
    assert abs(sample.Volume-expected)<.001
    assert 2*(ri-draft*d)>core+.7 and 2*(ro+draft*d)<seat-.7
    print('VOLUME',d,round(sample.Volume/1000,3),flush=True)
    sample.translate(V(-cx,-34,d-height))
    samples.append(sample)
    tray=tray.cut(cavity)
    for mark in [digit(cx-5,3.2,int(d)),digit(cx+1.4,3.2,5),cylinder(1.2,.9,height-.5,cx,3.75)]:
        tray=tray.cut(mark)
tray=save('Forma-P303',tray,(0,0,0))
tray.exportStep(str(root/'Forma-P303.step'))
# Z=0 on the upper surface of the base. Radial recess for solder and cables.
base=cylinder(66,8,-5).cut(cylinder(60.8,4,0))
base=base.fuse(cylinder(id_pcb-.6,3)).cut(cylinder(plug+.5,5.5,-1.5))
base=base.cut(box(28,10,9,7.3,-5,-3.6))
# Center the chamber by a raised rim. Engraved index at wire exit is given by the slot.
base=save('Baza-P303',base,(182,30,5))
# Conservative LED envelope for arbitrary rotation of the square packages.
pcb=cylinder(od,1.5).cut(cylinder(id_pcb,2))
leds=[turn(cylinder(math.sqrt(50),1.5,1.5,pcd/2,0),45*j) for j in range(8)]
dummy=Part.makeCompound([pcb]+leds)
def clear(a,b):
    assert a.common(b).Volume<.0001
clear(base,dummy)
for i,gap in enumerate([12.5,26.5]):
    h=gap+led_z
    suffix=str(gap).replace('.','_')
    chamber=cylinder(60,h+1.3).cut(cylinder(bore,h+4,-1)).cut(cylinder(seat,3,h))
    for sign in (-1,1):
        chamber=chamber.cut(cylinder(14,3,h,sign*25,0))
    chamber=save('Komora-'+suffix,chamber,(32+70*i,100,0))
    clear(chamber,base);clear(chamber,dummy)
    hub=cylinder(core,h-3,3).fuse(cylinder(plug,4,-1))
    center=save('Rdzen-'+suffix,hub,(150,87+i*28,1),True)
    star=hub.copy()
    for j in range(8):
        rib=box(17.65,fin,h-3.3,0,-fin/2,3.3)
        star=star.fuse(turn(rib,22.5+45*j))
    star=save('Sektory-'+suffix,star,(184+42*i,100,1),True)
    for obj in [center,star]:
        clear(obj,base);clear(obj,dummy);clear(obj,chamber)
    for sample in samples:
        lifted=sample.copy();lifted.translate(V(0,0,h))
        for obj in [center,star,chamber]:clear(obj,lifted)
        assert abs(lifted.BoundBox.ZMin-dummy.BoundBox.ZMax-gap)<.001
    print('CLEARANCE',gap,round(star.distToShape(dummy)[0],3),flush=True)
doc.recompute()
doc.saveAs(str(root/'P303.FCStd'))
print('COMPLETE',flush=True)
