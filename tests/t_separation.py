# Jeux séparés (30/12) : à la mise à jour, Nuzlocke retire ses anciens caches et ne touche jamais à ceux des autres jeux ni à leurs sauvegardes
from playwright.sync_api import sync_playwright
import srv
srv.serve(); ko = 0
def chk(v, t):
    global ko; ko += not v; print('ok ' if v else 'RATE', t)
AUTRES = ['croatie-coque-essai', 'autre-jeu-v1', 'nuance-v2']
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(); srv.routes(ctx); pg = ctx.new_page()
    pg.goto('http://127.0.0.1:8765/manifest.webmanifest')
    pg.evaluate("l=>Promise.all(l.map(n=>caches.open(n).then(c=>c.put('/x/'+n,new Response(n)))))", AUTRES + ['nz-v9'])
    pg.evaluate("()=>{localStorage.setItem('hr-col','carte=1');localStorage.setItem('autre-jeu','ok')}")
    pg.goto('http://127.0.0.1:8765/index.html')
    pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_function("caches.keys().then(k=>!k.includes('nz-v9'))", timeout=60000); pg.wait_for_timeout(1500)
    k = pg.evaluate("caches.keys()")
    chk('nz-v9' not in k, 'ancien cache de Nuzlocke retiré')
    for n in AUTRES: chk(n in k and pg.evaluate("n=>caches.open(n).then(c=>c.match('/x/'+n)).then(r=>r&&r.text())", n) == n, 'gardé : ' + n)
    chk(pg.evaluate("localStorage.getItem('hr-col')") == 'carte=1' and pg.evaluate("localStorage.getItem('autre-jeu')") == 'ok', 'sauvegardes des autres jeux intactes')
    b.close()
print('raté' if ko else 'tout est bon', ko); raise SystemExit(bool(ko))
