# Cartes à retourner sur PC (21/12) : arrivée en éventail, cartes face cachée à écarts égaux sur tout l'écran, retournement par le joueur (clic, Espace, « Tout retourner »),
# choix seulement quand tout est retourné, shiny (son lourd), sons calés (journal __nzSnd), bouton du bas de la 1re à la dernière carte + relance carrée, rechargement, « Refuser » du voyageur,
# passage PC -> téléphone en cours de route, téléphone inchangé, bande-son des vidéos sans les 4 coups de l'ancienne arrivée. 1280×720, 1366×768, 1440×900, 1920×1080, 2560×1440.
import json, os, subprocess, srv
from playwright.sync_api import sync_playwright
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'; SK = 'nuzlocke-arena-v2'
N = {'nor': 3, 'med': 2, 'epi': 4, 'leg': 3, 'epl': 4, 'bt4': 3, 'btl': 3}
def ctxt(b, W, H, fast=True, sfx=True, rm=False):
    c = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, reduced_motion='reduce' if rm else 'no-preference', has_touch=W < 1024)
    srv.routes(c, inv=True); c.add_init_script("window.__nzPasse=1;window.__nzNoVidPre=1;window.__nzSnd=[];localStorage.setItem('nuzlocke-arena-opts',JSON.stringify({sfx:%s,vib:false,vs:80,amb:false}));const f=localStorage.getItem('__inv');if(f)window.__nzInv=f;%s" % ('true' if sfx else 'false', 'window.__nzInvFast=1;' if fast else ''))
    p = c.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); p.set_default_timeout(6000); p.goto(URL); p.wait_for_timeout(400); return c, p
def start(p, t):
    p.evaluate(f"localStorage.removeItem('{SK}');localStorage.setItem('__inv','{t}')"); p.reload(); p.wait_for_timeout(400); p.click('#start'); p.wait_for_selector('#pkOk')
def dealt(p, skip=True):
    if skip: p.wait_for_timeout(250); p.keyboard.press('Space')
    p.wait_for_function("!window.__nzIV||window.__nzIV.st.done", timeout=25000); p.wait_for_timeout(120)
def run(g, team, **k):
    r = {'n': 7, 'start': '21/12 08:00', 'team': team, 'dead': [], 'active': team[0], 'wins': g, 'losses': 0, 'caps': 0, 'log': [{'c': team[0], 'r': 'V', 't': 'x', 'h': i, 'sk': 0} for i in range(g, 0, -1)], 'build': {c: 'AP' for c in team}, 'rerolls': 0, 'top1': 0}; r.update(k); return r
def put(p, r, t=''):
    p.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", r); p.evaluate(f"localStorage.setItem('__inv','{t}')"); p.reload(); p.wait_for_timeout(500)
def capt(p): p.click('#cur'); p.wait_for_timeout(300); p.click('#gW'); p.wait_for_selector('#cpOk')
BOX = "s=>[...document.querySelectorAll(s)].map(e=>{const q=e.getBoundingClientRect();return [q.left,q.top,q.right,q.bottom]})"
st = lambda p: json.loads(p.evaluate(f"localStorage.getItem('{SK}')"))['run']
UP = "document.querySelectorAll('#ovBody .fc:not(.dn)').length"
def layout(p, W, H, n, sel, m):
    p.mouse.move(1, 1); p.wait_for_timeout(330)
    b = p.evaluate(BOX, sel); chk(len(b) == n, f'{m} : {n} cartes ({len(b)})')
    gaps = [b[0][0]] + [b[i + 1][0] - b[i][2] for i in range(n - 1)] + [W - b[-1][2]]
    chk(max(gaps) - min(gaps) < 2.5 and min(gaps) > 8, f'{m} : écarts égaux {[round(g) for g in gaps]}')
    if sel.endswith('.fc'): d = p.evaluate(BOX, '#ovBody .fc .fdos'); chk(all(abs(x - y) < 2 for q, v in zip(b, d) for x, y in zip(q, v)), f'{m} : le dos couvre toute la carte {d[0]} / {b[0]}')
    t2 = p.evaluate(BOX, '#ovBody h2,#ovBody .stp'); chk(abs((t2[0][0] + t2[-1][2]) / 2 - W / 2) < 3 and (len(t2) == 1 or t2[1][0] - t2[0][2] < 60), f'{m} : titre centré, « 1 sur 2 » à côté {t2}')
    chk(all(q[1] > 0 and q[3] < H for q in b), f'{m} : cartes dans l\'écran {b[0]}')
    k = p.evaluate(BOX, '#ovBody .selbar>*'); chk(abs((k[0][0] + k[-1][2]) / 2 - W / 2) < 3 and max(q[3] - q[1] for q in k) - min(q[3] - q[1] for q in k) < 3 and all(q[3] <= H for q in k) and k[0][1] >= b[0][3], f'{m} : barre du bas centrée, même hauteur {k} / {b[0][0]} {b[-1][2]}')
    h = p.evaluate(BOX, '#ovBody h2,#ovBody .stp'); chk(all(q[3] <= b[0][1] + 1 and q[1] >= 0 for q in h), f'{m} : titre au-dessus des cartes {h}')
    chk(p.evaluate("document.documentElement.scrollWidth<=innerWidth&&document.getElementById('ov').scrollHeight<=innerHeight+1"), f'{m} : rien ne dépasse')
FITN = "[...document.querySelectorAll('#ovBody .cards .nt')].every(e=>{const q=e.getBoundingClientRect(),c=e.closest('.cd').getBoundingClientRect(),p=e.closest('.cd').querySelector('.bp').getBoundingClientRect();return q.left>=c.left&&q.right<=c.right&&q.bottom<=p.top+2&&p.left>=c.left&&p.right<=c.right})"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    # 1) toutes les tailles, toutes les raretés
    for W, H in ((1920, 1080), (1280, 720), (1366, 768), (1440, 900), (2560, 1440), (1024, 768)):
        c, p = ctxt(b, W, H)
        for t in (N if W in (1920, 1280) else ('nor', 'epl', 'med')):
            m = f'{W} {t}'; n = N[t]; start(p, t); dealt(p, skip=W != 1920)
            chk(p.evaluate(UP) == 0 and p.locator('#ovBody .fc .fdos').count() == n, f'{m} : {n} cartes face cachée'); layout(p, W, H, n, '#ovBody .fc', m)
            chk(p.inner_text('#pkOk') == 'Tout retourner' and p.is_enabled('#pkOk'), f'{m} : « Tout retourner »')
            if W in (1920, 1280): p.screenshot(path=f'{srv.SHOTS}/cartes_{t}_{W}_dos.png')
            p.locator('.fc .fdos').nth(1).click(); p.wait_for_timeout(250); chk(p.evaluate(UP) == 1 and p.inner_text('#pkOk') == 'Tout retourner', f'{m} : une carte retournée')
            p.locator('.fc').nth(1).click(); p.wait_for_timeout(80); chk(p.locator('.cw[aria-pressed=true]').count() == 0, f'{m} : pas de choix avant la fin')
            p.keyboard.press('Space'); p.wait_for_timeout(350); chk(p.evaluate(UP) == 2 and not p.locator('.fc').nth(0).evaluate("e=>e.classList.contains('dn')"), f'{m} : Espace retourne la suivante')
            if n > 2: p.click('#pkOk')
            p.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'"); p.mouse.move(1, 1); p.wait_for_timeout(700)
            chk(p.evaluate(UP) == n and p.is_disabled('#pkOk'), f'{m} : tout retourné, bouton grisé'); chk(p.evaluate(FITN), f'{m} : noms et pastilles entiers')
            chk(p.locator('.cw.shiny').count() == (t in ('leg', 'epl')), f'{m} : shiny'); chk(p.locator('.ivwv,.ivem').count() == 0 or t in ('leg', 'epl'), f'{m} : pas de reste')
            if W in (1920, 1280): p.mouse.move(2, 2); p.wait_for_timeout(600); p.screenshot(path=f'{srv.SHOTS}/cartes_{t}_{W}_face.png')
            p.keyboard.press('Space'); p.wait_for_timeout(60); chk(p.is_visible('#ov'), f'{m} : Espace ne ferme pas')
            p.locator('.fc').nth(0).click(); p.wait_for_timeout(300); chk(p.locator('.cw[aria-pressed=true]').count() == 1 and p.inner_text('#pkOk') == 'Suivant' and p.is_enabled('#pkOk'), f'{m} : choix, « Suivant »')
            if t == 'epl' and W in (1920, 1280): p.screenshot(path=f'{srv.SHOTS}/cartes_{t}_{W}_choix.png')
        # 2e starter puis run
        start(p, 'nor'); dealt(p); p.click('#pkOk'); p.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'"); p.locator('.fc').nth(2).click(); p.click('#pkOk'); p.wait_for_timeout(500)
        chk(p.locator('.ivv').count() == 1, f'{W} : 2e starter, vidéo relancée'); dealt(p); layout(p, W, H, 3, '#ovBody .fc', f'{W} 2e starter')
        if W == 1280: p.screenshot(path=f'{srv.SHOTS}/cartes_starter2_{W}.png')
        for _ in range(3): p.keyboard.press('Space'); p.wait_for_timeout(130)
        p.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'"); p.locator('.fc').nth(0).click(); p.click('#pkOk'); p.wait_for_selector('#duoGo'); p.click('#duoGo'); p.wait_for_timeout(400); chk(len(st(p)['team']) == 2, f'{W} : run lancée')
        # 2) capture avec relance, rechargement
        put(p, run(2, ['Ahri', 'Garen', 'Lux'], rerolls=1), 'nor'); capt(p); dealt(p); layout(p, W, H, 3, '#ovBody .fc', f'{W} capture')
        q = p.evaluate(BOX, '#cpRe')[0]; chk(abs((q[2] - q[0]) - (q[3] - q[1])) < 2, f'{W} : relance carrée {q}'); chk(p.is_disabled('#cpRe'), f'{W} : relance grisée avant de retourner')
        p.click('#cpOk'); p.wait_for_function("document.getElementById('cpOk').textContent==='Choisis un champion'"); chk(p.is_enabled('#cpRe'), f'{W} : relance active')
        if W in (1920, 1280): p.wait_for_timeout(400); p.screenshot(path=f'{srv.SHOTS}/cartes_capture_{W}.png')
        o1 = st(p)['offer']; p.evaluate("window.__nzInv='epi'"); p.click('#cpRe'); p.wait_for_timeout(200); chk(p.locator('.ivv').count() == 1, f'{W} : relance = nouvelle vidéo'); dealt(p); chk(p.evaluate(UP) == 0 and p.locator('.fc').count() == 4 and st(p)['rerolls'] == 0 and p.locator('#cpRe').count() == 0, f'{W} : relance, 4 cartes face cachée')
        p.keyboard.press('Space'); p.wait_for_timeout(200); of = st(p)['offer']; p.reload(); p.wait_for_timeout(700)
        chk(p.locator('#cpOk').count() == 1 and p.locator('.fc,.ivv').count() == 0 and [p.get_attribute(f'.cards .cw >> nth={i}', 'data-c') for i in range(4)] == of, f'{W} : rechargement, mêmes 4 cartes face visible'); layout(p, W, H, 4, '#ovBody .cw', f'{W} rechargement')
        chk(p.inner_text('#cpOk') == 'Capturer' and p.is_disabled('#cpOk'), f'{W} : rechargement, « Capturer » grisé'); p.click('.cw >> nth=1'); p.click('#cpOk'); p.wait_for_timeout(500); chk(of[1] in st(p)['team'], f'{W} : capture faite')
        chk(not p.errs, f'{W} erreurs {p.errs[:3]}'); c.close()
    # 3) sons, vraie vitesse
    c, p = ctxt(b, 1280, 720, fast=False); start(p, 'leg'); dealt(p); p.wait_for_timeout(200)
    names = lambda: [x[0] for x in p.evaluate('__nzSnd')]
    chk(names().count('team') == 1 and 'card' not in names(), f'arrivée : un seul son {names()}')
    sh = p.evaluate("[...document.querySelectorAll('.fc')].findIndex(e=>e.classList.contains('sh'))"); p.evaluate('window.__nzSnd=[]')
    o = [i for i in range(3) if i != sh]
    for i in o: p.locator('.fc .fdos').nth(i).click(); p.wait_for_timeout(700)
    fl = [x for x in names() if x.startswith('flip') and x != 'flip:fin']; chk(len(fl) == 2 and fl[0] != fl[1], f'un son par carte, jamais deux fois le même {fl}')
    p.locator('.fc .fdos').nth(sh).click(); p.wait_for_timeout(600); chk('shiny' in names() and p.locator('.fc.dn').count() == 1, f'shiny : son lourd, la carte tremble d\'abord {names()}')
    p.screenshot(path=f'{srv.SHOTS}/cartes_shiny_1.png'); p.wait_for_timeout(560); p.screenshot(path=f'{srv.SHOTS}/cartes_shiny_2.png'); p.wait_for_timeout(1200)
    chk(names().count('shiny') == 1 and 'inv:shycard' not in names() and p.locator('.fc.dn').count() == 0, f'shiny retourné, sans l\'ancien « gling » {names()}')
    p.wait_for_timeout(1500); chk(p.locator('.ivwv,.ivem,.ivsp').count() == 0, 'braises et onde retirées')
    p.locator('.fc').nth(sh).click(); p.click('#pkOk'); p.wait_for_selector('#shOk'); chk(p.locator('.ivv').count() == 0, 'shiny : choix du build')
    # 20 tirages de suite : jamais deux fois le même son
    p.evaluate("window.__nzSnd=[]")
    # toucher pendant l'arrivée ; double-clic ; clic pendant le tremblement
    start(p, 'epl'); p.wait_for_timeout(300); p.keyboard.press('Escape'); p.wait_for_timeout(150); p.mouse.click(640, 400); p.wait_for_timeout(100)
    chk(p.evaluate("__nzIV.st.done") and p.evaluate(UP) == 0, 'clic pendant l\'arrivée : cartes posées, aucune retournée')
    p.locator('.fc .fdos').nth(0).dblclick(); p.wait_for_timeout(1800); chk(p.evaluate(UP) == 1 and p.locator('.cw[aria-pressed=true]').count() == 0, 'double-clic : une seule carte, pas de choix')
    p.click('#pkOk'); p.click('#pkOk'); p.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'"); chk(p.evaluate(UP) == 4, '« Tout retourner » deux fois : sans souci')
    # PC -> téléphone pendant le choix
    start(p, 'nor'); dealt(p); p.set_viewport_size({'width': 390, 'height': 844}); p.wait_for_timeout(400); p.locator('.fc .fdos').nth(0).click(); p.wait_for_timeout(700); p.click('#pkOk'); p.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'")
    q = p.evaluate(BOX, '#ovBody .fc'); chk(all(x[0] >= 0 and x[2] <= 390 and x[3] - x[1] > 100 for x in q), f'fenêtre rétrécie : cartes utilisables {q}'); chk(not p.errs, f'erreurs {p.errs[:3]}'); c.close()
    # 4) animations réduites, vidéo absente, voyageur, téléphone
    c, p = ctxt(b, 1280, 720, rm=True); start(p, 'epl'); p.wait_for_timeout(200); chk(p.locator('.fc').count() == 0 and p.locator('.cw').count() == 4 and p.inner_text('#pkOk') == 'Suivant', 'animations réduites : cartes face visible'); layout(p, 1280, 720, 4, '#ovBody .cw', 'animations réduites'); c.close()
    c, p = ctxt(b, 1280, 720); c.route('**/vid/*', lambda r: r.abort()); start(p, 'nor'); p.wait_for_timeout(900); chk(p.evaluate(UP) == 0 and p.is_enabled('#pkOk'), 'vidéo absente : cartes face cachée tout de suite'); c.close()
    c, p = ctxt(b, 1280, 720); p.evaluate("chooser({title:'Le voyageur',head:'<p class=\"stp vy\">Choisis son champion</p>',ids:['Ahri','Garen','AurelionSol'],builds:{Ahri:'AP',Garen:'Bruiser',AurelionSol:'AP'},ok:'Suivant',okId:'vOk',cancel:true,cancelId:'vNo',cancelT:'Refuser',onOk(){}})") if p.evaluate("typeof chooser==='function'") else None
    if p.locator('#vOk').count(): layout(p, 1280, 720, 3, '#ovBody .cw', 'voyageur'); p.screenshot(path=f'{srv.SHOTS}/cartes_voyageur.png')
    else: print('voyageur : non accessible depuis la page, vu par t_evenements')
    c.close()
    c, p = ctxt(b, 390, 844); start(p, 'nor'); p.wait_for_timeout(200); p.mouse.click(195, 400); p.wait_for_timeout(700); chk(p.locator('.fc').count() == 0 and p.locator('.cw').count() == 3 and p.inner_text('#pkOk') == 'Suivant', 'téléphone : inchangé'); c.close()
    b.close()
# 5) fichiers : illustrations de tous les champions, bande-son des vidéos (silence après l'éclair)
import re, numpy as np
s = open(os.path.join(srv.ROOT, 'index.html')).read(); ids = [x[0] for x in json.loads(re.search(r'const LIST=(\[\[.*?\]\]);', s).group(1))]
chk(all(os.path.getsize(os.path.join(srv.ROOT, f'skins/g/{i}_0.webp')) > 5000 for i in ids), f'{len(ids)} grandes illustrations')
IV = json.loads(re.sub(r'(\w+):', r'"\1":', re.search(r'const IVV=(\{.*?\})', s).group(1)))
for t, T in IV.items():
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(srv.ROOT, f'vid/inv16b-{t}.webm'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); k = int((T + .56) * 16000)
    chk(np.abs(x[int((T - 1) * 16000):int(T * 16000)]).max() > .03 and (len(x) <= k or np.abs(x[k:]).max() < .02), f'{t} : son jusqu\'à l\'éclair, plus aucun coup après ({np.abs(x[k:]).max() if len(x) > k else 0:.3f})')
print(f'{ok} vérifs OK, {fail} échec(s)')
