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
BK = ['relance', 'bouclier', 'grace', 'choix', 'stratege', 'etendard', 'recon']; P2 = ['surprise', 'voyageur', 'mentor', 'brouillard', 'fat0', 'fat1', 'fat2', 'fat3', 'fatigue', 'maigre', 'dette', 'impose']; ALL = ['pacte', 'defi'] + BK + P2
SW = open(os.path.join(srv.ROOT, 'sw.js'), encoding='utf-8').read()
for f in ALL:
    a = Image.open(os.path.join(srv.ROOT, 'img/ev', f + '.webp')).convert('RGBA'); al = a.getchannel('A')
    chk(a.size == (256, 256) and al.getpixel((0, 0)) < 8 and al.getpixel((255, 255)) < 8 and al.getextrema()[1] == 255, f'{f} : 256 px, fond transparent')
    chk(f"'{f}'" in SW.split("'img/ev/'")[0], f'{f} : dans le cache hors connexion')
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
with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(1024, 600), (1280, 720), (1440, 900), (1920, 1080), (2560, 1440)]:
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(ctx, ev=True); ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); T = f'{W}x{H}'
        def put(r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(350)
        def cur(): pg.click('#cur'); pg.wait_for_timeout(300)
        full = {k: 1 for k in BK[1:]}
        for g, k, f in ((7, 'pact', 'pacte'), (4, 'defi', 'defi')):
            put(mk(g, rerolls=1, bon=full)); r = good(pg, f'#mtnIn .evm.evbig.{k}', [f], 40, f'{T} montagne', W, H)
            c = pg.locator('#cur').bounding_box(); cx, cy = c['x'] + c['width'] / 2, c['y'] + c['height'] / 2
            chk(r and r[0]['x'] > cx and r[0]['b'] < cy + 4, f'{T} {f} : à côté du numéro de la game')
            put(mk(g - 2)); good(pg, f'#mtnIn .evm.{k}:not(.evbig)', [f], 28, f'{T} montagne, plus loin', W, H)
        put(mk(7, rerolls=1, bon=full)); r = good(pg, '#bres .bk', BK, 44, f'{T} réserve', W, H)
        chk(all(a['b'] <= b['y'] + .5 for a, b in zip(r, r[1:])), f'{T} réserve : icônes sans chevauchement')
        for k in BK:
            pg.click(f'#bres .bk[data-k={k}]'); pg.wait_for_timeout(120); good(pg, '#ovBody .bki', [k], 96, f'{T} fiche', W, H); pg.evaluate("document.getElementById('ov').hidden=true")
        put(mk(7, rerolls=-1, bon={'bouclier': -1})); good(pg, '#bres .bk.neg', ['relance', 'bouclier'], 44, f'{T} dette', W, H)
        chk(all('rgb(224, 103, 94)' in x for x in pg.eval_on_selector_all('#bres .bk.neg svg', 'e=>e.map(x=>getComputedStyle(x).filter)')), f'{T} dette : halo rouge')
        seen = set()
        for _ in range(12):
            put(mk(1)); cur(); ks = pg.eval_on_selector_all('.pof', 'e=>e.map(x=>x.dataset.k)'); good(pg, '.pof .oi', ks, 60, f'{T} pacte', W, H); seen |= set(ks)
            chk(pg.evaluate(TXT, '.pof .pt'), f'{T} pacte : texte libre')
            if len(seen) == 7: break
        good(pg, '.stagP', ['pacte'], 34, f'{T} titre du pacte', W, H, False)
        k = ks[0]; pg.evaluate("document.querySelector('.pof').click()"); pg.wait_for_timeout(100); good(pg, '.pof.on .oi', [k], 60, f'{T} pacte choisi', W, H)
        pg.evaluate("document.getElementById('pOk').click()"); pg.wait_for_timeout(450); good(pg, '.band.bandP .bi', ['pacte'], 44, f'{T} bandeau du pacte', W, H); chk(pg.evaluate(TXT, '.band.bandP'), f'{T} bandeau : texte libre')
        # planche 2 : prix du pacte, surprises
        A = 'Ahri'
        for o, w in (([{'k': 'bouclier', 'p': 'epuis', 'c': A}, {'k': 'relance', 'p': 'fatigue'}, {'k': 'grace', 'p': 'maigre'}], ['fat2', 'fatigue', 'maigre']), ([{'k': 'etendard', 'p': 'dette'}, {'k': 'recon', 'p': 'impose', 'c': A}, {'k': 'choix', 'p': 'epuis', 'c': A}], ['dette', 'impose', 'fat2'])):
            put(mk(1, ev={'g': 2, 'k': 'pact', 'st': 0, 'o': o})); cur(); good(pg, '.pof .pp i', w, 40, f'{T} prix', W, H); chk(pg.evaluate(TXT, '.pof .pp'), f'{T} prix : texte libre')
            b = pg.locator('#ovBody').bounding_box(); chk(b['y'] >= 0 and b['y'] + b['height'] <= H, f'{T} pacte entier')
        for s in ('mentor', 'brouillard'):
            put(mk(3, ev={'g': 4, 'k': 'surp', 'st': 1, 's': s, 'fog': 'Garen'})); cur(); good(pg, '.band .bi', [s], 44, f'{T} bandeau', W, H); chk(pg.evaluate(TXT, '.band'), f'{T} {s} : texte libre')
        pg.click('#gW'); pg.wait_for_timeout(350); good(pg, '.stagS', ['brouillard'], 34, f'{T} brouillard gagné', W, H, False)
        put(mk(3, ev={'g': 4, 'k': 'surp', 'st': 0, 's': 'voyageur', 'vo': ['Vi', 'Zed', 'Lux'], 'vb': {}})); pg.evaluate("voyOut('Vi')"); pg.wait_for_timeout(150); good(pg, '.stagS', ['voyageur'], 34, f'{T} voyageur', W, H, False)
        for g in range(3, 48, 3):
            put(mk(g)); r = good(pg, '#mtnIn .evm.evbig.surp', ['surprise'], 40, f'{T} game {g + 1}', W, H)
            q = pg.evaluate(IM, '#mtnIn .evm:not(.evbig)')
            if r and q: a, b = r[0], q[0]; chk(abs((a['x'] + a['r'] - b['x'] - b['r']) / 2) >= 22 or abs((a['y'] + a['b'] - b['y'] - b['b']) / 2) >= 29, f'{T} game {g + 1} : « ? » ne touche pas l\'icône suivante')
        for win in (True, False):
            put(mk(4)); cur(); good(pg, '.stagD', ['defi'], 34, f'{T} titre du défi', W, H, False)
            good(pg, '.dfo:first-of-type .stake>span', ['relance'] * 2, 22, f'{T} mise facile', W, H, False); pg.locator('.dfo').first.click(); pg.click('#dOk'); pg.wait_for_timeout(350)
            good(pg, '.band.bandD .bi', ['defi'], 44, f'{T} bandeau du défi', W, H)
            if pg.locator('#ovBody .pk[aria-pressed=true]').count() == 0: pg.locator('#ovBody .pk:not(.fog)').first.click()
            pg.click('#gW' if win else '#gL'); pg.wait_for_timeout(350)
            if not win: pg.click('#ovBody button.defeat'); pg.wait_for_timeout(450)
            pg.evaluate("document.querySelector('.dres').getAnimations().forEach(a=>a.finish())"); good(pg, '.dres', ['relance'], 110, f'{T} résultat du défi', W, H); b = pg.locator('#ovBody').bounding_box(); chk(b['y'] >= -1 and b['y'] + b['height'] <= H + 1, f'{T} résultat entier')
        chk(not er, f'{T} erreurs {er[:2]}'); ctx.close()
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_timeout(2500); ctx.set_offline(True)
    n = pg.evaluate("async l=>{let n=0;for(const f of l){const r=await caches.match('img/ev/'+f+'.webp');if(r&&r.ok)n++}return n}", ALL); chk(n == 21, f'hors connexion : {n}/21'); br.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
