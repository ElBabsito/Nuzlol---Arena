# Grandes illustrations (22/12) : skins/p en 1280×720 pour TOUS les skins, utilisées par l'Équipe et la fiche (PC et téléphone), repli si une image manque, ancien dossier skins/c retiré du cache
import json, os, io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
SK = json.load(open(os.path.join(srv.ROOT, 'skins.json')))
for c, l in SK.items():
    for n, _ in l:
        f = os.path.join(srv.ROOT, f'skins/p/{c}_{n}.webp'); chk(os.path.exists(f) and Image.open(f).size == (1280, 720) and os.path.getsize(f) > 5000, f)
chk(len(os.listdir(os.path.join(srv.ROOT, 'skins/p'))) == sum(map(len, SK.values())), 'aucun fichier en trop'); chk(not os.path.exists(os.path.join(srv.ROOT, 'skins/c')), 'skins/c retiré')
import re as _re, os as _os; VSW = _re.search(r"V='(nz-v\d+)'", open(_os.path.join(srv.ROOT, 'sw.js')).read()).group(1)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'
def run(team, skin): return {'n': 1, 'start': 'x', 'team': team, 'dead': [], 'wins': 2, 'losses': 0, 'caps': 0, 'camps': [], 'reserve': [], 'rerolls': 0, 'top1': 0, 'build': {c: 'AP' for c in team}, 'skin': skin, 'log': [{'c': team[0], 'r': 'V', 't': 'x', 'h': 2}, {'c': team[1], 'r': 'V', 't': 'x', 'h': 1}]}
T = ['Warwick', 'Ahri', 'Fiddlesticks', 'Zaahen', 'MonkeyKing']; S = {'Warwick': 45, 'Ahri': 97, 'Fiddlesticks': 37, 'MonkeyKing': 26}
def lum(b): return np.asarray(Image.open(io.BytesIO(b)).convert('L'), float)
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H, m in [(1920, 1080, 0), (1440, 900, 0), (1280, 720, 0), (390, 844, 1), (360, 640, 1)]:
        for casse in (0, 1):
            ctx = b.new_context(viewport={'width': W, 'height': H}, service_workers='block', **(dict(is_mobile=True, has_touch=True) if m else {})); srv.routes(ctx)
            ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}');localStorage.setItem('nuzlocke-arena-v2',%s)" % json.dumps(json.dumps({'run': run(T, S)})))
            if casse: ctx.route('**/skins/p/*', lambda r: r.fulfill(status=404, body=''))
            pg = ctx.new_page(); er = []; bad = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.on('response', lambda r: bad.append(r.url) if r.status >= 400 and not casse else None)
            tag = f'{W}{" sans image" if casse else ""}'; pg.goto(URL); pg.wait_for_timeout(500); pg.click('.fb[data-p=team]'); pg.wait_for_timeout(900)
            for c in T:
                q = pg.locator(f'.tlist .cw[data-c={c}] .cd' if m else f'.pnw[data-c={c}] .pni'); bg = q.evaluate('e=>getComputedStyle(e).backgroundImage'); chk(f'skins/p/{c}_{S.get(c, 0)}.webp' in bg.split(',')[0], f'{tag} {c} Équipe {bg[:90]}')
                v = lum(q.screenshot()); chk(v.std() > 14, f'{tag} {c} : carte bien dessinée ({v.std():.0f})')
            pg.locator('.tlist .cw[data-c=Ahri]' if m else '.pnw[data-c=Ahri]').click(); pg.wait_for_timeout(900); q = pg.locator('.fpic' if m else '.pnf'); bg = q.evaluate('e=>getComputedStyle(e).backgroundImage')
            chk('skins/p/Ahri_97.webp' in bg.split(',')[0], f'{tag} fiche'); chk(lum(q.screenshot()).std() > 14, f'{tag} fiche bien dessinée'); chk(not er and not [u for u in bad if 'favicon' not in u], f'{tag} erreurs {er[:2]} {bad[:3]}')
            if not casse: pg.screenshot(path=f'{srv.SHOTS}/grandes_fiche_{W}.png')
            ctx.close()
    # mise à jour : l'ancien dossier quitte le cache, le reste y demeure
    ctx = b.new_context(); pg = ctx.new_page(); pg.goto('http://127.0.0.1:8765/skins.json')
    pg.evaluate("caches.open('nz-pack').then(async c=>{for(const u of ['skins/c/Ahri_1.webp','skins/l/Ahri_1.webp'])await c.put('http://127.0.0.1:8765/'+u,new Response('x'))})")
    pg.goto(URL); pg.wait_for_function("navigator.serviceWorker.ready.then(()=>true)"); pg.wait_for_timeout(1500)
    k = pg.evaluate("caches.open('nz-pack').then(c=>c.keys()).then(k=>k.map(r=>r.url))"); chk(not [u for u in k if '/skins/c/' in u] and any(u.endswith('skins/l/Ahri_1.webp') for u in k), f'cache nettoyé {k[:4]}'); chk(pg.evaluate('v=>caches.has(v)', VSW), 'service worker à jour')
    b.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(bool(fail))
