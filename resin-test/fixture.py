"""Interchangeable diffusion samples. Run with FreeCADCmd."""
from pathlib import Path
import FreeCAD as App, Part, MeshPart

# PARAMETRY (mm)
diameter=10.5
pitch=12.5
thicknesses=[1.5,2.5,3.5]
gaps=[12.5,26.5]
slot=11.8
root=Path(__file__).resolve().parent
(root/'stl').mkdir(exist_ok=True)
V=App.Vector
doc=App.newDocument('ResinBench')
def box(x,y,z,dx,dy,dz):
    return Part.makeBox(dx,dy,dz,V(x,y,z))
def cyl(x,y,z,d,h):
    return Part.makeCylinder(d/2,h,V(x,y,z))
def save(name,shape,where):
    shape=shape.removeSplitter()
    assert len(shape.Solids)==1 and shape.isValid()
    mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
    assert mesh.isSolid()
    mesh.write(str(root/'stl'/(name+'.stl')))
    obj=doc.addObject('Part::Feature',name)
    obj.Label=name
    obj.Shape=shape
    obj.Placement=App.Placement(V(*where),App.Rotation())
    bb=shape.BoundBox
    print('OK',name,bb.XLength,bb.YLength,bb.ZLength,flush=True)
    return shape
pins=[(5,6),(93,30),(5,30),(93,6)]
base=box(0,0,0,98,36,2.8)
for x,y in pins:
    base=base.fuse(cyl(x,y,2.8,3.6,3))
for i in range(-2,3):
    base=base.cut(cyl(49+pitch*i,18,-1,diameter,5))
base=save('LED5',base,(0,0,0))
chambers=[]
for gap in gaps:
    block=box(0,0,0,98,36,gap+1.2)
    block=block.cut(box(17,18-slot/2,-1,64,slot,gap+4))
    block=block.cut(box(7.6,4.6,gap,82.8,26.8,3))
    for x,y in pins:
        block=block.cut(cyl(x,y,-1,4.2,gap+4))
    for x in [8,90]:
        block=block.cut(cyl(x,18,gap,14,3))
    chamber=save('Gap'+str(int(gap*10)),block,(0,46+len(chambers)*45,0))
    chambers.append(chamber)
    lift=chamber.copy();lift.translate(V(0,0,2.8))
    assert base.common(lift).Volume<1e-5
frames=[]
for i,h in enumerate(thicknesses):
    frame=box(0,0,0,82,26,h).cut(box(5,5,-1,72,16,h+2))
    for j in range(i+1):
        frame=frame.cut(cyl(0,8+5*j,-1,2.4,h+2))
    frame=save('Frame'+str(int(h*10)),frame,(114,40*i,0))
    frames.append(frame)
    for gap,chamber in zip(gaps,chambers):
        moved=frame.copy();moved.translate(V(8,5,gap))
        assert chamber.common(moved).Volume<1e-5
# Block under each narrow end leaves rear solder pads accessible.
foot=box(0,0,0,12,40,16).cut(box(-1,1.7,14,14,36.6,4))
save('Foot',foot,(114,121,0))
doc.recompute()
doc.saveAs(str(root/'ResinBench.FCStd'))
print('COMPLETE',flush=True)
