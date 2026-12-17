from math import *
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
from ezdxf.path import Path
import ezdxf,cairosvg,cv2,numpy as np
from pathlib import Path as File
def flower():
 def p(i,x,y):
  a=i*pi/4
  return '%.4f %.4f '%(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
 r='M'+p(0,-12.55,-30.3)
 for i in range(8):
  r+='C'+p(i,-10.1,-35.8)+p(i,-5.7,-38.5)+p(i,0,-38.5)+'C'+p(i,5.7,-38.5)+p(i,10.1,-35.8)+p((i+1)%8,-12.55,-30.3)
 r+='ZM'+p(0,0,-28.3)
 for i in range(8):
  j=(i+1)%8
  r+='C'+p(i,5.6,-28.3)+p(i,3.8,-20.3)+p(i,7.3,-17.624)+'C'+p(j,-3.8,-20.3)+p(j,-5.6,-28.3)+p(j,0,-28.3)
 return r+'Z'
shapes={
'C':'M75 51 L64 51 C62 41 54 35 42 35 C28 35 19.5 45 19.5 60 C19.5 75.5 28 85 42 85 C54 85 62 79.5 64 69 L75 69 C72.8 85.5 60.5 95.3 42 95.3 C21.8 95.3 9 81.7 9 60 C9 38.5 21.8 24.7 42 24.7 C60.5 24.7 73 34.6 75 51Z',
'O':flower(),
'L':'M175 26.5L185.9 26.5L185.9 82.8L231.3 82.8L231.3 93.5L175 93.5Z',
'R':'M328 30.5 C338 27.5 347 25.8 357 25.8 C377 25.8 386.5 34.5 386.5 48 C386.5 55.8 382.5 62.3 376.2 66.9 C381.3 73.8 383.6 83.3 384 93.5 L373 93.5 C372.8 85.7 370.9 78.1 367.2 72.6 C358.4 76.9 348.4 78.6 338.8 78.6 L338.8 93.5L328 93.5Z M338.8 38.2 L338.8 47.6 C351 46.6 361.8 50.1 369.5 57.4 C373.4 54.7 375.5 51 375.5 47.3 C375.5 39.9 369.1 36.2 357 36.2 C350.1 36.2 344.1 37.1 338.8 38.2Z M338.8 58.2L338.8 68.3 C346.5 68.3 353.3 67.1 360.1 64 C354.2 59.4 346.8 57.6 338.8 58.2Z',
'M':'M401.5 93.5 L401.5 26.5 L410 26.5 C422 26.5 433.7 33.2 442.1 42.2 C450.5 33.2 462.2 26.5 474.2 26.5 L482.7 26.5 L482.7 93.5 L471.6 93.5 L471.6 36.9 C463.4 37.8 455.1 43.6 448.8 50.9 C454.5 59.4 458 68.4 458 77.3 C458 87.5 452.2 93.9 442.1 93.9 C432 93.9 426.2 87.5 426.2 77.3 C426.2 68.4 429.7 59.4 435.4 50.9 C429.1 43.6 420.8 37.8 412.6 36.9 L412.6 93.5Z M442.1 60.8 C438.9 66.1 436.8 72.3 436.8 77.3 C436.8 81.3 438.4 83.7 442.1 83.7 C445.8 83.7 447.4 81.3 447.4 77.3 C447.4 72.3 445.3 66.1 442.1 60.8Z',
'A':'M492.5 93.5 C495.6 80.4 501.9 69.8 510.2 63.8 C510.8 51.3 517.3 36.7 525.8 26.5 L538.3 26.5 L568.5 93.5 L556.5 93.5 L531.2 37 C526.2 44.1 522.9 51.5 521.2 59.1 C532 56.9 541.6 63.2 541.6 73.6 C541.6 81.3 536.2 87 528 87 C520.6 87 515.5 82.4 512.3 75.7 C508.2 79.6 504.9 86.8 503.4 93.5Z M521.6 69.1 C522.6 73.2 525.2 76.9 528.2 76.9 C530.4 76.9 531.7 75.4 531.7 73.5 C531.7 69.7 527.1 67.1 521.6 69.1Z'}
W=736.5;s=600/W;H=77*s
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="600mm" height="{H:.6f}mm" viewBox="9 21 736.5 77"><title>Colormama</title>'
doc=ezdxf.new('R2010',units=4); m=doc.modelspace()
for i,(ch,x) in enumerate(zip('COLORMAMA',[0,122.4,0,275.6,0,0,0,177,177])):
 pen=RecordingPen();parse_path(shapes[ch],pen); y=59.5 if ch=='O' else 0
 name=ch+str(i+1);doc.layers.add(name)
 d=''
 for cmd,args in pen.value:
  pts=[(a+x,b+y) for a,b in args]
  d+=dict(moveTo='M',lineTo='L',curveTo='C',closePath='Z')[cmd]+' '.join(f'{a:.4f} {b:.4f}' for a,b in pts)
  if cmd=='moveTo':path=Path(pts[0])
  if cmd=='lineTo':path.line_to(pts[0])
  if cmd=='curveTo':path.curve4_to(pts[2],pts[0],pts[1])
  if cmd=='closePath':
   path.close()
   a=[((pt.x-9)*s,(98-pt.y)*s) for pt in path.flattening(.018)]
   m.add_lwpolyline(a[:-1],close=True,dxfattribs={'layer':name})
 svg+=f'<path id="{name}" fill-rule="evenodd" d="{d}"/>'
svg+='</svg>'
n='Colormama-600mm'
File(n+'.svg').write_text(svg)
doc.saveas(n+'.dxf')
cairosvg.svg2pdf(bytestring=svg.encode(),write_to=n+'.pdf')
cairosvg.svg2png(bytestring=svg.encode(),output_width=1473,output_height=154,background_color='white',write_to='preview.png')
r=cv2.imread('ref.jpeg',0)[21:98,9:746]<128
v=cv2.resize(cv2.imread('preview.png',0),(737,77))<128
print('IOU',np.sum(r&v)/np.sum(r|v))
a=ezdxf.readfile(n+'.dxf');print(a.units,len(a.modelspace()),all(e.closed for e in a.modelspace()),len(a.audit().errors),H)
