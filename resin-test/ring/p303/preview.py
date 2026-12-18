import os,xmlrpc.client
root=os.getcwd()
rpc=xmlrpc.client.ServerProxy('http://127.0.0.1:9875',allow_none=True)
print(str(rpc.execute_code(f"""
import FreeCAD as App,FreeCADGui as Gui,Part,math
root='{root}'
model=App.openDocument(root+'/P303.FCStd')
def showdoc(doc,angle,filename):
    Gui.activeDocument().activeView().setCameraOrientation(App.Rotation(App.Vector(0,0,1),angle).multiply(App.Rotation(App.Vector(1,0,0),27)))
    Gui.activeDocument().activeView().fitAll()
    Gui.updateGui()
    Gui.activeDocument().activeView().saveImage(root+'/'+filename,1400,900,'White')
for i,ob in enumerate(model.Objects):
    ob.ViewObject.Visibility=True
    ob.ViewObject.DisplayMode='Flat Lines'
    ob.ViewObject.ShapeColor=(0.42,0.75,0.72) if i==0 else (0.53,0.67,0.80) if i in (2,5) else (0.98,0.71,0.32)
    ob.ViewObject.LineWidth=1.1
showdoc(model,8,'Zestaw.png')
demo=App.newDocument('P303_preview')
def put(shape,name,color,xyz):
    f=demo.addObject('Part::Feature',name)
    f.Shape=shape
    f.Placement=App.Placement(App.Vector(*xyz),App.Rotation())
    f.ViewObject.ShapeColor=color
    f.ViewObject.DisplayMode='Flat Lines'
    f.ViewObject.LineWidth=1.25
for i in [0,1]:
    x=74*i
    for j in [1,2,3+i]:
        ob=model.Objects[j]
        put(ob.Shape.copy(),ob.Name,ob.ViewObject.ShapeColor,(x,0,0))
    board=Part.makeCylinder(15,1.5).cut(Part.makeCylinder(7.5,2))
    put(board,'PCB',(0.13,0.31,0.32),(x,0,0))
    for k in range(8):
        a=k*math.pi/4
        put(Part.makeBox(5,5,1.5),'LED',(1.0,0.96,0.64),(x+12*math.cos(a)-2.5,12*math.sin(a)-2.5,1.5))
demo.recompute()
showdoc(demo,0,'Porownanie.png')
"""))[:500])
