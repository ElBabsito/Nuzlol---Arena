# Note « Inspiration » (Splinter) dans l'écran Options : présence, texte, place, largeur 360/390, captures.
import os, srv
from playwright.sync_api import sync_playwright
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
os.makedirs('captures', exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (360, 390):
        ctx = b.new_context(viewport={'width': w, 'height': 800}, device_scale_factor=2); srv.routes(ctx)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://localhost:8765/index.html'); pg.wait_for_timeout(900)
        for _ in range(2):  # ouvrir, fermer, rouvrir
            pg.evaluate('openOpts()'); pg.wait_for_timeout(500)
            n = pg.locator('.insp')
            chk(n.count() == 1, f'{w} : un seul encadré')
            t = n.inner_text()
            chk(t.startswith('Inspiration') and 'streamer Splinter' in t and 'sans but commercial' in t, f'{w} : texte')
            chk(pg.evaluate("()=>{const i=document.querySelector('.insp'),l=document.querySelector('.legal');return !!(i&&l&&i.compareDocumentPosition(l)&Node.DOCUMENT_POSITION_FOLLOWING)}"), f'{w} : avant la mention Riot')
            n.scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            bb = n.bounding_box()
            chk(bb and bb['x'] >= 0 and bb['x'] + bb['width'] <= w and bb['y'] >= 0 and bb['y'] + bb['height'] <= 800, f'{w} : visible, sans débordement')
            chk(pg.evaluate('document.documentElement.scrollWidth') <= w, f'{w} : pas de défilement horizontal')
            chk(pg.evaluate("getComputedStyle(document.querySelector('.insp b')).color") == 'rgb(230, 203, 134)', f'{w} : Splinter en doré')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
            if pg.locator('.insp').count(): pg.evaluate("document.querySelector('.insp').closest('.sheet, [role=dialog]')?.querySelector('button[aria-label*=ermer], .x')?.click()"); pg.wait_for_timeout(300)
        pg.evaluate('openOpts()'); pg.wait_for_timeout(500); pg.locator('.insp').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
        pg.screenshot(path=f'captures/i_options_{w}.png')
        chk(not errs, f'{w} : erreurs JS {errs}')
        ctx.close()
    b.close()
print(f't_insp : {ok}/{ok + fail}')
