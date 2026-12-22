# Skins rangés dans le jeu (skins/) : fichiers complets et lisibles, téléchargement en arrière-plan (champions du run d'abord),
# ligne « Skins hors connexion » dans les Options, affichage direct et hors connexion une fois téléchargés, pause sans connexion
import json, os, re, time
from PIL import Image
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = json.load(open(os.path.join(ROOT, 'skins.json')))
L = json.load(open(os.path.join(ROOT, 'skins', 'liste.json')))
F = set(L['f'])
# ---------- fichiers ----------
chk(L['n'] == len(L['f']) and len(F) == len(L['f']), 'liste.json cohérente')
miss = [f for f in L['f'] if not os.path.exists(os.path.join(ROOT, f))]
chk(not miss, f'fichiers de la liste présents {miss[:3]}')
tot = sum(os.path.getsize(os.path.join(ROOT, f)) for f in L['f'] if os.path.exists(os.path.join(ROOT, f)))
chk(abs(tot - L['octets']) < 1000 and tot < 130e6, f'poids total {tot/1e6:.1f} Mo')
bad = []
SIZE = {'t': (160, 160), 'l': (308, 560), 'p': (1280, 720), 'g': (760, 720)}
for f in L['f']:
    try:
        im = Image.open(os.path.join(ROOT, f)); im.load()
        if im.size != SIZE[f.split('/')[1]]: bad.append(f)
    except Exception: bad.append(f)
chk(not bad, f'images lisibles et à la bonne taille {bad[:3]}')
lmiss = [(c, n) for c, l in SK.items() for n, _ in l if f'skins/l/{c}_{n}.webp' not in F]
tmiss = [(c, n) for c, l in SK.items() for n, _ in l if n and f'skins/t/{c}_{n}.webp' not in F]
print(f'  {len(F)} images, {tot/1e6:.1f} Mo ; absentes chez Riot : grille {len(lmiss)}, vignettes {len(tmiss)}')
chk(len(lmiss) < 0.03 * sum(len(l) for l in SK.values()), f'grille : presque tous les skins présents ({len(lmiss)} absents)')
chk(all(f'skins/l/{c}_0.webp' in F for c in SK), 'grille : tous les Classiques présents')
chk(any(f.startswith('skins/t/Fiddlesticks_') for f in F), 'Fiddlesticks (nom différent chez Riot) présent')
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
TEAM = ['Ahri', 'Jinx', 'Lux', 'Thresh']
RUN = {'n': 1, 'start': 'x', 'team': TEAM, 'dead': [], 'active': 'Ahri', 'wins': 2, 'losses': 0, 'caps': 0, 'camps': [],
       'reserve': ['Yasuo'], 'log': [{'c': 'Ahri', 'r': 'V', 't': 'x', 'h': 2, 'sk': 3}, {'c': 'Jinx', 'r': 'V', 't': 'x', 'h': 1, 'sk': 4}],
       'rerolls': 0, 'top1': 0, 'build': {c: 'AP' for c in TEAM + ['Yasuo']}, 'skin': {'Ahri': 3, 'Jinx': 4, 'Lux': 6}}
INIT = "if(!localStorage.getItem('nuzlocke-arena-v2')){localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}');localStorage.setItem('nz-pack-test','1');localStorage.setItem('nuzlocke-arena-v2',%s)}" % json.dumps(json.dumps({'run': RUN}))
champ = lambda u: u.split('/')[-1].rsplit('_', 1)[0]
with sync_playwright() as p:
    b = p.chromium.launch()
    # ---------- téléchargement complet, avec le service worker ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}); ctx.add_init_script(INIT)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    reqs = []; pg.on('request', lambda r: reqs.append(r.url) if '/skins/' in r.url and 'liste.json' not in r.url else None)
    t0 = time.time(); pg.goto(URL); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
    pg.wait_for_function("NZPK.st==='run'&&NZPK.d>40", timeout=30000)
    pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#pkl'); chk(t.startswith('téléchargement ·') and '%' in t, f'Options : avancement affiché ({t})')
    pg.screenshot(path=srv.SHOTS + '/sp_options_dl.png')
    first = [champ(u) for u in reqs[:60]]
    mine = set(TEAM + ['Yasuo']); nmine = sum(len([n for n, _ in SK[c]]) + 2 * len([n for n, _ in SK[c] if n]) for c in mine)
    chk(all(c in mine for c in first[:min(60, nmine)]), f'champions du run téléchargés en premier {first[:12]}')
    pg.wait_for_function("NZPK.st==='ok'", timeout=400000, polling=1000)
    dt = time.time() - t0
    chk(pg.inner_text('#pkl') == 'prêts ✓', f'Options : « prêts ✓ » ({pg.inner_text("#pkl")})')
    pg.screenshot(path=srv.SHOTS + '/sp_options_ok.png')
    n = pg.evaluate("caches.open('nz-pack').then(c=>c.keys()).then(k=>k.length)")
    chk(n >= L['n'], f'cache nz-pack complet ({n}/{L["n"]}) en {dt:.0f} s')
    print(f'  téléchargement complet en {dt:.0f} s ({len(set(reqs))} requêtes)')
    chk(pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>!!(r&&r.active))"), 'service worker actif')
    # ---------- relance : rien à retélécharger ----------
    reqs.clear(); pg.reload(); pg.wait_for_timeout(600)
    pg.wait_for_function("NZPK.st==='ok'", timeout=30000)
    net = [u for u in reqs]
    chk(pg.evaluate("NZPK.d===NZPK.n"), 'relance : tout est déjà là')
    # ---------- hors connexion : tout s'affiche directement ----------
    ctx.set_offline(True); pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
    chk(pg.evaluate("[...document.querySelectorAll('#mtnIn .nd img.skt')].every(i=>i.complete&&i.naturalWidth>0&&i.getAttribute('src').startsWith('skins/t/'))"), 'hors connexion : médaillons en skin')
    pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); pg.locator('.cw[data-c=Ahri]').click(); pg.wait_for_timeout(300)
    t1 = time.time(); pg.click('.frow[data-k=skin]'); pg.wait_for_selector('.sgrid')
    pg.wait_for_function("[...document.querySelectorAll('.sim img')].every(i=>i.classList.contains('skl'))", timeout=5000, polling=16)
    dt = (time.time() - t1) * 1000
    srcs = pg.evaluate("[...document.querySelectorAll('.sim img')].map(i=>[i.getAttribute('src'),i.naturalWidth])")
    chk(all(s.startswith('skins/l/Ahri_') and w == 308 for s, w in srcs) and len(srcs) == len(SK['Ahri']), f'hors connexion : grille des skins complète {srcs[:2]}')
    chk(dt < 900, f'hors connexion : grille affichée en {dt:.0f} ms')
    print(f'  grille de {len(srcs)} skins affichée en {dt:.0f} ms (hors connexion)')
    pg.wait_for_timeout(300); pg.screenshot(path=srv.SHOTS + '/sp_grille.png')
    # un autre champion, jamais affiché avant, hors connexion
    ok_other = pg.evaluate("Promise.all(['skins/l/Zed_1.webp','skins/t/Zed_1.webp','skins/p/Zed_1.webp'].map(u=>fetch(u).then(r=>r.ok).catch(()=>false)))")
    chk(all(ok_other), f'hors connexion : skins de champions jamais affichés disponibles {ok_other}')
    ctx.set_offline(False)
    chk(len(errs) == 0, f'erreurs JS {errs[:2]}')
    ctx.close()
    # ---------- pas de connexion : pause, reprise ----------
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block'); ctx.add_init_script(INIT)
    cnt = {'n': 0}
    def cut(rt):
        cnt['n'] += 1
        rt.abort() if cnt['n'] > 30 else rt.continue_()
    PAT = re.compile(r'/skins/[tlp]/'); ctx.route(PAT, cut)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(600)
    pg.wait_for_function("NZPK.st==='pause'", timeout=60000)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
    pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(300)
    t = pg.inner_text('#pkl'); chk(t.startswith('en pause') and 'pas de connexion' in t, f'Options : pause affichée ({t})')
    d0 = pg.evaluate("NZPK.d")
    ctx.unroute(PAT)
    pg.evaluate("dispatchEvent(new Event('online'))")
    pg.wait_for_function(f"NZPK.d>{d0}+50", timeout=60000)
    chk(True, 'reprise quand la connexion revient')
    chk(len(errs) == 0, f'erreurs JS (pause) {errs[:2]}')
    ctx.close()
    # ---------- tests automatiques : pas de téléchargement sans le drapeau ----------
    ctx = b.new_context(service_workers='block'); pg = ctx.new_page(); reqs = []
    pg.on('request', lambda r: reqs.append(r.url) if '/skins/' in r.url else None)
    pg.goto(URL); pg.wait_for_timeout(3500)
    chk(not reqs, 'sans drapeau de test : aucun téléchargement pendant les tests')
    ctx.close()
    b.close()
print(f'{ok} OK, {fail} échec(s)')
raise SystemExit(1 if fail else 0)
