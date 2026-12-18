import os,xmlrpc.client
root=os.getcwd()
rpc=xmlrpc.client.ServerProxy('http://127.0.0.1:9875',allow_none=True)
print(str(rpc.execute_code(f"""
import FreeCAD as App, FreeCADGui as Gui
rdoc=App.openDocument('{root}/Test-pierscienia.FCStd')
for i,ob in enumerate(rdoc.Objects):
 ob.ViewObject.Visibility=True
 ob.ViewObject.DisplayMode='Flat Lines'
 ob.ViewObject.ShapeColor=[(0.39,0.76,0.72),(0.92,0.67,0.32),(0.42,0.64,0.78),(0.42,0.64,0.78)][i]
 ob.ViewObject.LineWidth=1.2
v=Gui.activeDocument().activeView()
v.setCameraOrientation(App.Rotation(App.Vector(0,0,1),10).multiply(App.Rotation(App.Vector(1,0,0),31)))
v.fitAll()
Gui.updateGui()
v.saveImage('{root}/Podglad.png',1300,1060,'White')
"""))[:200])
