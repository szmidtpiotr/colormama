from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    assert page.goto('https://colormama.studio-colorbox.com/').status==200
    page.wait_for_function('window.loaded',timeout=8000)
    for i,n in enumerate([228,140,159]):
        page.locator('#sizes button').nth(i).click()
        assert page.evaluate('sets[ind].n')==n
        for j in range(4):
            page.locator('#views button').nth(j).click()
            assert page.evaluate('view')==j
    assert page.evaluate('document.body.scrollWidth')==390
    assert not errors,errors
    print(page.title(), 'OK')
    browser.close()
