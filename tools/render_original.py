from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,base64
p=sync_playwright().start();b=p.chromium.launch(args=['--no-sandbox']);page=b.new_page(viewport={'width':1000,'height':920});page.on('pageerror',lambda e: print(e,file=sys.stderr));page.goto((Path(__file__).resolve().parents[1]/'visualization'/ 'Colormama.html').as_uri()+'#test');page.wait_for_function('ready',timeout=4000)
if len(sys.argv)==1:
 page.screenshot(path='screen.jpg')
 for k in range(2):
  page.locator('#variants button').nth(k).click()
  for i in range(5):
   page.locator('#views button').nth(i).click()
   page.locator('canvas').screenshot(path=f'v{k}{i}.jpg')
 page.set_viewport_size({'width':350,'height':900});print(page.evaluate('document.body.scrollWidth'))
else:
 for i in range(360):
  s=page.evaluate("""i=>{let j=i%180;if(j===0){v=i>=180?1:0;build()}t=j/20;A=-20*Math.pow(Math.cos(j/180*Math.PI),4);B=-A*.48;$('#fx').selectedIndex=j<105?0:4;$('#halo').checked=j>104;draw();return cv.toDataURL('image/jpeg',.92).split(',')[1]}""",i)
  sys.stdout.buffer.write(base64.b64decode(s))
b.close()
