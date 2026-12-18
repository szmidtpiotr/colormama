import FreeCAD as App, Part, MeshPart, json, os, sys
V=App.Vector
# PARAMETRY (mm)
socket=10.5
screw=3.4
base_thickness=2.0
housing_height=7.6
insert_height=10
root=os.path.dirname(os.path.abspath(__file__))
profiles=json.load(open(os.path.join(root,'profiles.json')))
def wire(points):
    return Part.makePolygon([V(x,y,0) for x,y in points+[points[0]]])
def circle(x,y,d):
    return Part.Wire([Part.makeCircle(d/2,V(x,y,0))])
def block(outer,holes,height):
    return Part.makeFace([wire(outer)]+holes,'Part::FaceMakerBullseye').extrude(V(0,0,height))
def build(l):
    mounts=[circle(x,y,screw) for x,y in l['ears']]
    holes=[circle(x,y,socket) for x,y in l['leds']]
    back=block(l['shell'],mounts+holes,base_thickness)
    if l['insert']:
        ext=block(l['insert'][0],[wire(q) for q in l['insert'][1:]]+holes,insert_height)
    else:
        ext=block(l['shell'],mounts+[wire(l['inner'])],housing_height-base_thickness)
    ext.translate(V(0,0,base_thickness))
    return back.fuse(ext).removeSplitter()
def export(s,file):
    assert s.isValid() and len(s.Solids)==1 and s.Volume>0, file
    mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.035,AngularDeflection=.16,Relative=False)
    assert mesh.isSolid(),file
    mesh.write(file)
    bb=s.BoundBox
    print('OK',file,round(bb.XLength,2),round(bb.YLength,2),round(bb.ZLength,2),round(s.Volume/1000,1),flush=True)
for width,letters in profiles.items():
    doc=App.newDocument('Colormama'+width)
    folder=os.path.join(root,'stl',width)
    os.makedirs(folder,exist_ok=True)
    for l in letters:
        shape=build(l)
        export(shape,os.path.join(folder,l['name']+'.stl'))
        obj=doc.addObject('Part::Feature','Case'+l['name'])
        obj.Label=l['name']+' - '+str(len(l['leds']))+' LED'
        obj.Shape=shape
        obj.Placement=App.Placement(V(l['x'],l['y'],0),App.Rotation())
    doc.recompute()
    doc.saveAs(os.path.join(root,'Colormama-'+width+'.FCStd'))
    App.closeDocument(doc.Name)
print('COMPLETE',flush=True)
