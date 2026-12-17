from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,base64
p=sync_playwright().start();b=p.chromium.launch(args=['--no-sandbox']);page=b.new_page(viewport={'width':1000,'height':920});page.on('pageerror',lambda e: print(e,file=sys.stderr));page.goto((Path(__file__).resolve().parents[1]/'visualization'/ 'Colormama-LED.html').as_uri()+'#test');page.wait_for_function('ready',timeout=4000)
print(page.evaluate('tracks.map(r=>r.length)'),file=sys.stderr)
if len(sys.argv)==1:
 for i in [3,11,15]:
  page.evaluate(f't={i};draw()');page.locator('canvas').screenshot(path=f'd{i}.jpg')
else:
 for i in range(144):
  s=page.evaluate("""i=>{t=i/12; if(i===120)$('#fx').selectedIndex=8;draw();let tmp=make(1120,560);tmp.drawImage(cv,0,0,1120,560);return tmp.canvas.toDataURL('image/jpeg',.91).split(',')[1]}""",i)
  sys.stdout.buffer.write(base64.b64decode(s))
b.close()
