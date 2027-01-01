import json
# Icônes d'événements (images peintes du 23/12, planches 1 et 2, PC) : fichiers, bonne image sur chaque écran, ni rond ni cadre, rien ne dépasse, hors connexion
import os
from PIL import Image
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'
q = lambda k: k if k in BK else 'obj-' + k
BK = ['relance', 'bouclier', 'grace', 'choix', 'stratege', 'etendard']; P2 = ['surprise', 'voyageur', 'mentor', 'brouillard', 'fat0', 'fat1', 'fat2', 'fat3', 'fatigue', 'maigre', 'dette', 'impose']; ALL = ['pacte', 'defi'] + BK + P2 + ['de']
SW = open(os.path.join(srv.ROOT, 'sw.js'), encoding='utf-8').read()
for f in ALL:
    a = Image.open(os.path.join(srv.ROOT, 'img/ev', f + '.webp')).convert('RGBA'); al = a.getchannel('A')
    chk(a.size == (256, 256) and al.getpixel((0, 0)) < 8 and al.getpixel((255, 255)) < 8 and al.getextrema()[1] == 255, f'{f} : 256 px, fond transparent')
    chk(f"'{f}'" in SW.split("'img/ev/'")[0] or f'img/ev/{f}.webp' in SW, f'{f} : dans le cache hors connexion')
T4 = ('Mordekaiser', 'Ahri', 'Garen', 'Jinx')
def mk(g, **kw):
    log = []
    for i in range(1, g + 1):
        log.append({'c': T4[i % 4], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T4[(i // 3) % 4], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    r = {'f2': 1, 'n': 3, 'start': 'x', 'team': list(T4), 'dead': [], 'active': T4[0], 'wins': g, 'losses': 0, 'caps': g // 3, 'log': log, 'build': {c: 'AP' for c in T4}, 'rerolls': 0, 'top1': 0}; r.update(kw); return r
IM = """async s=>{const o=[];for(const e of document.querySelectorAll(s)){const v=e.querySelector('svg.eimg');if(!v){o.push({h:null});continue}const h=v.querySelector('image').getAttribute('href'),i=new Image();i.src=h;await i.decode().catch(()=>{});
 const a=v.getBoundingClientRect(),q=getComputedStyle(e);o.push({h:h.replace('img/ev/','').replace('.webp',''),n:i.naturalWidth,w:a.width,x:a.left,y:a.top,r:a.right,b:a.bottom,bd:parseFloat(q.borderTopWidth),bg:q.backgroundImage+q.backgroundColor,sh:q.boxShadow})}return o}"""
def good(pg, sel, want, w, tag, W, H, bare=True, inn=None):
    r = pg.evaluate(IM, sel); chk([x['h'] for x in r] == want, f"{tag} images {[x['h'] for x in r]} au lieu de {want}")
    for x in r:
        if not x['h']: continue
        chk(x['n'] == 256 and abs(x['w'] - w) < 1, f"{tag} {x['h']} chargée, {w} px ({x['w']})")
        chk(x['x'] >= 0 and x['r'] <= W + .5, f"{tag} {x['h']} dans l'écran {x}")
        if bare: chk(x['bd'] == 0 and x['bg'] == 'nonergba(0, 0, 0, 0)' and x['sh'] == 'none', f"{tag} {x['h']} ni rond ni cadre {x}")
    return r
TXT = """s=>[...document.querySelectorAll(s)].every(b=>{const v=b.querySelector('svg.eimg');if(!v)return true;const a=v.getBoundingClientRect();return [...b.querySelectorAll('b,span.od,span.bd')].filter(t=>!t.contains(v)).every(t=>{const z=t.getBoundingClientRect();return z.left>=a.right-1||z.right<=a.left+1||z.top>=a.bottom-1||z.bottom<=a.top+1})&&b.scrollWidth<=b.clientWidth+1})"""
def band(pg, want, tag, W): r = pg.evaluate("()=>[...document.querySelectorAll('.arb')].map(b=>{const v=b.querySelector(':scope>.eimg');const z=b.getBoundingClientRect();return [v.querySelector('image').getAttribute('href').split('/').pop().replace('.webp',''),v.getBoundingClientRect().width,z.left,z.right,b.scrollWidth<=b.clientWidth+1]})"); chk([x[0] for x in r][:len(want)] == want and all(x[1] >= 24 and x[2] >= 0 and x[3] <= W + .5 and x[4] for x in r), f'{tag} {r}')
with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(1024, 600), (1280, 720), (1440, 900), (1920, 1080), (2560, 1440)]:
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(ctx, ev=True); ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); T = f'{W}x{H}'
        def put(r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(350)
        def cur(): pg.click('#cur'); pg.wait_for_timeout(300)
        full = {k: 1 for k in BK[1:]}
        for g, k, f in ((7, 'pact', 'pacte'), (4, 'defi', 'defi'), (3, 'surp', 'surprise')):
            put(mk(g, rerolls=1, bon=full)); pg.add_style_tag(content='.evstep .eimg{animation:none!important}'); good(pg, f'#mtnIn .evm.evstep.{k}', [f], 66, f'{T} montagne', W, H)
            if g > 3: put(mk(g - 2)); good(pg, f'#mtnIn .evm.evmid.{k}', [f], 26, f'{T} montagne, plus loin', W, H, False)
        put(mk(7, rerolls=1, bon=full)); pg.click('#sac'); pg.wait_for_selector('.zk'); pg.wait_for_timeout(900); F2 = '.zkF.q .zkI'
        for k in BK:
            pg.click(f'{F2}[data-k={k}]'); pg.wait_for_timeout(300); chk(pg.locator('.zkD h3').count() == 1 and pg.locator('.zkI.on').get_attribute('data-k') == k, f'{T} fiche {k}'); pg.click(f'{F2}[data-k={k}]')
        pg.mouse.move(5, H - 5); pg.wait_for_timeout(600); w0 = pg.locator(F2 + ' svg').first.bounding_box()['width']; good(pg, F2, BK, w0, f'{T} sac', W, H)
        q_ = pg.eval_on_selector_all(F2, "e=>e.map(x=>{const r=x.getBoundingClientRect(),f=x.closest('.zkF').getBoundingClientRect();return [r.left,r.right,r.top,r.bottom,f.left,f.right,f.top,f.bottom]})")
        chk(all(a[1] <= b[0] + 1 or a[3] <= b[2] + 1 for a, b in zip(q_, q_[1:])), f'{T} sac : icônes sans chevauchement'); chk(all(a[0] >= a[4] and a[1] <= a[5] and a[2] >= a[6] and a[3] <= a[7] for a in q_), f'{T} sac : icônes dans l’encadré {q_}')
        put(mk(7, rerolls=-1, bon={'bouclier': -1})); chk('neg' in pg.get_attribute('#sac', 'class') and pg.inner_text('#sac b') == '−2', f'{T} dette sur la sacoche')
        seen = set()
        for _ in range(12):
            put(mk(1)); cur(); ks = pg.eval_on_selector_all('.rco', 'e=>e.map(x=>x.dataset.k)'); good(pg, '.rco .g', [q(k) for k in ks], 48 * min(W / 1440, H * 2.05 / 1440), f'{T} pacte', W, H); seen |= set(ks)
            if len(seen) >= 12: break
        good(pg, '.rcL .rcI', [q(ks[0])], 150 * max(W, H * 1.7778) / 1440, f'{T} main', W, H)
        pg.evaluate("document.getElementById('pOk').click()"); pg.wait_for_selector('#gW', timeout=9000); pg.wait_for_timeout(450); band(pg, ['pacte'], f'{T} bandeau du pacte', W)
        # planche 2 : prix du pacte, surprises
        A = 'Ahri'
        for o, w in (([{'k': 'bouclier', 'p': 'epuis', 'c': A}, {'k': 'relance', 'p': 'fatigue'}, {'k': 'grace', 'p': 'maigre'}], ['fat2', 'fatigue', 'maigre']), ([{'k': 'etendard', 'p': 'dette'}, {'k': 'grace', 'p': 'impose', 'c': A}, {'k': 'choix', 'p': 'epuis', 'c': A}], ['dette', 'impose', 'fat2'])):
            put(mk(1, ev={'g': 2, 'k': 'pact', 'st': 0, 'o': o})); cur(); good(pg, '.rco .p', w, 48 * min(W / 1440, H * 2.05 / 1440), f'{T} prix', W, H)
            b = pg.locator('#ovBody').bounding_box(); chk(b['y'] >= 0 and b['y'] + b['height'] <= H, f'{T} pacte entier')
        for s in ('mentor', 'brouillard'):
            put(mk(3, ev={'g': 4, 'k': 'surp', 'st': 1, 's': s, 'fog': 'Garen'})); cur(); band(pg, [s], f'{T} bandeau', W)
        pg.click('#gW'); pg.wait_for_timeout(350); chk('PERCÉ LE BROUILLARD' in pg.inner_text('#ovBody').upper() and pg.locator('.g.fog').count() == 1, f'{T} brouillard gagné')
        put(mk(3, ev={'g': 4, 'k': 'surp', 'st': 0, 's': 'voyageur', 'vo': ['Vi', 'Zed', 'Lux'], 'vb': {}})); pg.evaluate("voyOut('Vi')"); pg.wait_for_timeout(150); good(pg, '.stagS', ['voyageur'], 34, f'{T} voyageur', W, H, False)
        for win in (True, False):
            put(mk(4)); cur(); ob = json.loads(pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run']['ev']['o'][0].get('ob'); good(pg, '.dfp.p0 .sk', ['obj-' + str(ob)], 54 * max(W / 1440, H / 810 if W / H > 1.7 else 0), f'{T} mise facile (objet)', W, H); chk(pg.locator('.dfp.p0 .sk .eimg').count() == 2, f'{T} mise facile : relance en jeu'); good(pg, '.dfp.p1 .sk', ['bouclier'], 58 * max(W / 1440, H / 810 if W / H > 1.7 else 0), f'{T} mise difficile', W, H); pg.locator('.dfp').first.click(); pg.click('#dOk'); pg.wait_for_timeout(1500)
            band(pg, ['defi'], f'{T} bandeau du défi', W)
            if pg.locator('#ovBody .pk[aria-pressed=true]').count() == 0: pg.locator('#ovBody .pk:not(.fog)').first.click()
            pg.click('#gW' if win else '#gL'); pg.wait_for_timeout(350)
            if not win: pg.click('#ovBody button.defeat'); pg.wait_for_timeout(450)
            pg.evaluate("document.getElementById('ovBody').getAnimations({subtree:true}).forEach(a=>a.finish())"); good(pg, '.dres', ['obj-' + str(ob), 'obj-piece'] if win else ['relance'], pg.locator('.dres svg').first.bounding_box()['width'], f'{T} résultat du défi', W, H); b = pg.locator('#ovBody').bounding_box(); chk(b['y'] >= -1 and b['y'] + b['height'] <= H + 1, f'{T} résultat entier')
        chk(not er, f'{T} erreurs {er[:2]}'); ctx.close()
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_timeout(2500); ctx.set_offline(True)
    n = pg.evaluate("async l=>{let n=0;for(const f of l){const r=await caches.match('img/ev/'+f+'.webp');if(r&&r.ok)n++}return n}", ALL); chk(n == len(ALL), f'hors connexion : {n}/{len(ALL)}'); br.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
