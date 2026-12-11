from playwright.sync_api import sync_playwright
from srv import serve
serve()
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context();pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/index.html');pg.wait_for_timeout(1500)
    print('sw',pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))"))
    print('manifest',pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json()).then(j=>j.name+' '+j.icons.length)"))
    n=pg.evaluate("Promise.all([...document.querySelectorAll('img')].map(i=>i.complete&&i.naturalWidth>0)).then(a=>a.length)")
    ctx.set_offline(True);pg.reload();pg.wait_for_timeout(800);print('hors ligne titre',pg.title(),pg.is_visible('#start'))
    print('erreurs',errs);b.close()
