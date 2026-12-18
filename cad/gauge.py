import os,FreeCAD as App,Part,MeshPart
V=App.Vector
root=os.path.dirname(os.path.abspath(__file__))
s=Part.makeBox(68,18,2).cut(Part.makeCylinder(2.6,4,V(0,9,-1)))
for i,d in enumerate([10.1,10.3,10.5,10.7]):
    s=s.cut(Part.makeCylinder(d/2,4,V(11+16*i,9,-1)))
assert s.isValid()
mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.02,AngularDeflection=.13,Relative=False)
assert mesh.isSolid()
mesh.write(os.path.join(root,'stl','gauge.stl'))
print('GAUGE_OK')
