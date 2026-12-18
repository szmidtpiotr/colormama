from pathlib import Path
Path("preview").mkdir(exist_ok=True)
from playwright.sync_api import sync_playwright
import base64
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1200,'height':1000})
 errors=[]
 page.on('pageerror',lambda e: errors.append(str(e)))
 page.goto(Path('output/Colormama-symulacja.html').resolve().as_uri()+'#still')
 page.wait_for_function('window.loaded',timeout=4000)
 page.select_option('#mode',index=2)
 for i in [0,1,2]:
  page.locator('#sizes button').nth(i).click()
  for j in [0,1,2,3]:
   page.locator('#views button').nth(j).click()
   data=page.evaluate("canvas.toDataURL('image/jpeg',.92).split(',')[1]")
   Path(f'preview/s{i}{j}.jpg').write_bytes(base64.b64decode(data))
 page.screenshot(path='preview/interface.jpg',full_page=True)
 for j in range(9):page.select_option('#letter',index=j)
 page.set_viewport_size({'width':360,'height':740})
 assert page.evaluate('document.body.scrollWidth')==360
 assert not errors,errors
 b.close()
