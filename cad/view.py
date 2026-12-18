import os,xmlrpc.client
root=os.getcwd()
rpc=xmlrpc.client.ServerProxy('http://127.0.0.1:9875',allow_none=True)
for w in (800,700):
 code=f"""
import FreeCAD as App, FreeCADGui as Gui
model=App.openDocument('{root}/Colormama-{w}.FCStd')
for obj in model.Objects:
 obj.ViewObject.Visibility=True
 obj.ViewObject.DisplayMode='Shaded'
 obj.ViewObject.ShapeColor=(0.28,0.68,0.64)
view=Gui.activeDocument().activeView()
view.viewAxonometric()
view.fitAll()
"""
 print(str(rpc.execute_code(code))[:200])
