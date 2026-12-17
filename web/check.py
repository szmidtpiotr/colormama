from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844})
 page.on('pageerror',lambda e: print(e))
 page.on('console',lambda msg:print(msg.text[:240]) if msg.type=='error' else None)
 print(page.goto('https://colormama.studio-colorbox.com/').status,page.title())
 page.wait_for_function('ready && t>0.1',timeout=8000)
 page.locator('#variants button').nth(1).click()
 print(page.evaluate('[v,dots.length,document.body.scrollWidth,t]'))
 page.locator('#views button').nth(4).click()
 print(page.evaluate('view'))
 b.close()
