# Vidéos d'invocation hors connexion (20/12) : rangées en arrière-plan dans le cache nz-vid du service worker,
# puis jouées sans réseau (starter et capture), page rechargée hors ligne ; ancien cache nz-v9 remplacé par le cache courant ;
# 21/12 : vidéos 16:9 (vid/inv16b-*.webm), les anciennes verticales (vid/inv-*.webm) sont retirées du cache nz-vid
import srv
from playwright.sync_api import sync_playwright
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
import re as _re, os as _os; VSW = _re.search(r"V='(nz-v\d+)'", open(_os.path.join(srv.ROOT, 'sw.js')).read()).group(1)
srv.serve()
K = ['nor', 'med', 'epi', 'leg', 'epl', 'bt4', 'btl']
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True)
    srv.routes(ctx, inv=True)
    ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts',JSON.stringify({sfx:false,vib:false,vs:80,amb:false}));const f=localStorage.getItem('__inv');if(f)window.__nzInv=f;window.__nzInvFast=1")
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8765/rien.html'); pg.wait_for_timeout(200)
    pg.evaluate("caches.open('nz-vid').then(c=>c.put('/vid/inv-nor.webm',new Response('ancienne')))")
    pg.goto('http://127.0.0.1:8765/index.html'); pg.wait_for_timeout(1500)
    chk(pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))"), 'service worker actif')
    pg.reload(); pg.wait_for_timeout(9000)
    got = pg.evaluate("caches.open('nz-vid').then(c=>c.keys()).then(k=>k.map(r=>r.url.split('/').pop()))")
    chk(sorted(got) == sorted(f'inv16b-{k}.webm' for k in K), f'les 7 vidéos rangées en arrière-plan ({got})')
    names = pg.evaluate("caches.keys()"); chk(VSW in names and 'nz-v9' not in names and 'nz-vid' in names, f'caches {names}')
    ctx.set_offline(True)
    for k in ('epl', 'med'):
        pg.evaluate(f"localStorage.removeItem('nuzlocke-arena-v2');localStorage.setItem('__inv','{k}')"); pg.reload(); pg.wait_for_timeout(900)
        chk(pg.is_visible('#start'), f'{k} : page rechargée hors ligne')
        pg.click('#start'); pg.wait_for_timeout(600)
        chk(pg.evaluate("(()=>{const v=document.querySelector('.ivv video');return !!v&&v.currentTime>0&&!v.paused})()"), f'{k} : vidéo jouée hors ligne (depuis le cache)')
        t = 0
        while pg.evaluate("document.getElementById('ovBody').classList.contains('ivon')") and t < 40: pg.wait_for_timeout(200); t += 1
        pg.wait_for_timeout(900)
        rev = pg.evaluate('window.__nzIvRev'); chk(rev is not None and rev > 5, f'{k} : vidéo allée jusqu\'à l\'éclair hors ligne ({rev})')
    chk(not errs, f'erreurs {errs[:3]}')
    b.close()
print(f'{ok} vérifs OK, {fail} échec(s)')
