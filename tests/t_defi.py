# Défi plein écran sur PC (24/12) : deux portes (facile à gauche, difficile à droite), décor terre / neige animé par rcFx, choix acté puis écran de la game
import os
from PIL import Image
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'; SW = open(os.path.join(srv.ROOT, 'sw.js'), encoding='utf-8').read()
for d in ('terre', 'neige'): chk(Image.open(os.path.join(srv.ROOT, f'img/renc/defi-{d}.webp')).size == (1344, 756) and f'img/renc/defi-{d}.webp' in SW, f'décor {d}')
chk('img/ev/de.webp' in SW, 'dé hors connexion')
T4 = ('Mordekaiser', 'Ahri', 'Garen', 'Jinx')
def mk(g, team=T4, **kw):
    log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': team[(i // 3) % len(team)], 'r': 'C', 't': 'x', 'h': i})
    log.reverse(); r = {'f2': 1, 'n': 3, 'start': 'x', 'team': list(team), 'dead': [], 'active': team[0], 'wins': g, 'losses': 0, 'caps': g // 3, 'camps': [10, 20, 30, 40], 'camp': 9, 'log': log, 'build': {c: 'AP' for c in team}, 'rerolls': 0, 'top1': 0}; r.update(kw); return r
T5 = ['Mordekaiser', 'AurelionSol', 'Renata', 'MissFortune', 'TwistedFate']
A = [{'id': 'moins', 'c': 'Jinx'}, {'id': 'build'}]; B = [{'id': 'zero', 'cs': ['Ahri', 'Garen']}, {'id': 'fatigue', 'c': 'Garen'}]
C5 = [{'id': 'zero', 'cs': T5}, {'id': 'fatigue', 'c': 'AurelionSol'}]; D5 = [{'id': 'moins', 'c': 'MissFortune'}, {'id': 'fatigue', 'c': 'TwistedFate'}]; S = [{'id': 'build'}]
GEO = """()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});const over=[];document.querySelectorAll('.dfp .in>em,.dfp .in>b,.dfp .sk,.dfp .sk *,.rcA button').forEach(e=>{if(e.closest('svg'))return;if(e.scrollWidth>e.clientWidth+2&&e.clientWidth)over.push(e.className+' '+e.innerText)});
 const h=document.createRange();h.selectNodeContents(document.querySelector('.rcT h2'));const t=h.getBoundingClientRect();return {T:[[t.left,t.top,t.right,t.bottom]],X:q('.dfp .in>*'),P:q('.dfp'),A:q('.rcA button'),S:q('.rcS')[0],over}}"""
PIX = "()=>{const c=document.querySelector('.rcC'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0,h=0;for(let i=3;i<d.length;i+=4){if(d[i]>8)n++;h=(h*31+d[i-3]+d[i]*7)>>>0}return [n,h]}"
REG = "([x,y,w,h])=>{const d=document.querySelector('.rcC').getContext('2d').getImageData(x,y,w,h).data;let s=0;for(let i=0;i<d.length;i+=4)s+=(d[i]+d[i+1]+d[i+2])*d[i+3]/255;return s/(w*h)}"
hit = lambda a, b: a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1
with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(1024, 600), (1024, 768), (1280, 720), (1280, 1024), (1366, 650), (1440, 900), (1920, 950), (1920, 1080), (2560, 1080), (2560, 1440), (3440, 1440)]:
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(ctx, ev=True); ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); T = f'{W}x{H}'
        def put(r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(350)
        st = lambda: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
        def op(g, o, **k): put(mk(g - 1, ev={'g': g, 'k': 'defi', 'st': 0, 'o': o}, **k)); pg.click('.evstep'); pg.wait_for_selector('.rcC'); pg.wait_for_timeout(350)
        def game(m): pg.wait_for_selector('#gW', timeout=6000); chk(pg.locator('.dfp').count() == 0 and not pg.evaluate("document.getElementById('ovBody').classList.contains('go')"), f'{T} {m} : écran de la game propre')
        for g, o, dec, k in ((5, A, 'terre', {}), (29, B, 'terre', {}), (35, C5, 'neige', {'team': T5}), (47, D5, 'neige', {'team': T5}), (11, S, 'terre', {})):
            op(g, o, **k); G = pg.evaluate(GEO); chk(f'defi-{dec}' in pg.eval_on_selector('.rcS', 'e=>getComputedStyle(e).backgroundImage'), f'{T} game {g} : décor {dec}')
            chk(pg.inner_text('.rcT').strip().lower() == 'relève un défi', f'{T} titre'); chk(not G['over'], f"{T} game {g} débordement {G['over']}")
            al = G['T'] + G['X'] + G['A']; chk(all(b[0] >= -1 and b[1] >= -1 and b[2] <= W + 1 and b[3] <= H + 1 for b in al), f'{T} game {g} : tout dans l’écran')
            chk(not any(hit(x, y) for x in G['X'] for y in G['A'] + G['T']), f'{T} game {g} : rien ne se chevauche'); chk(all(not hit(x, y) for i, x in enumerate(G['X']) for y in G['X'][i + 1:]), f'{T} game {g} : lignes séparées')
            x0, y0, x1, y1 = G['S']; u = (y1 - y0) / 756; heads = {'p0': 465, 'p1': 400}
            for c, hy in heads.items():
                if pg.locator('.' + c).count(): b = pg.eval_on_selector(f'.{c} .sk', 'e=>e.getBoundingClientRect().bottom'); chk(b < y0 + hy * u, f'{T} game {g} {c} : l’adversaire reste visible ({b:.0f} / {y0 + hy * u:.0f})')
            a, b = G['A']; chk(abs((a[2] - a[0]) - (b[2] - b[0])) < 1.5, f'{T} boutons de même largeur'); chk(pg.is_disabled('#dOk') and pg.locator('[aria-pressed=true]').count() == 0, f'{T} rien de choisi au départ')
            chk(pg.locator('.dfp').count() == len(o) and [pg.locator('.dfp').nth(i).get_attribute('data-d') for i in range(len(o))] == [d['id'] for d in o], f'{T} bons défis'); chk('nclume' not in pg.inner_text('.rcD'), f'{T} plus de mention de l’Enclume')
            sk = pg.eval_on_selector_all('.dfp .sk', 'e=>e.map(x=>x.innerText.replace(/\\s+/g," ").trim()+x.querySelector("image").getAttribute("href"))'); chk(sk == [f'+1 Victoire −1 Défaiteimg/ev/{"relance" if d["id"] in ("moins", "zero") else "bouclier"}.webp' for d in o], f'{T} enjeu {sk}')
            for i in range(len(o)):
                pg.locator('.dfp').nth(i).click(); pg.wait_for_timeout(80); chk(pg.locator('.dfp[aria-pressed=true]').count() == 1 and pg.locator('.dfp').nth(i).get_attribute('aria-pressed') == 'true' and not pg.is_disabled('#dOk'), f'{T} porte {i} choisie')
            if len(o) == 1: chk(pg.locator('.dfp.p1').count() == 1 and pg.locator('.rcK.k0.on').count() == 1, f'{T} défi seul : porte de gauche éteinte')
            if W in (1280, 1920, 2560): pg.screenshot(path=f'{srv.SHOTS}/defi_{W}x{H}_{g}.png')
        # animation : quelque chose bouge, la porte choisie est plus vive, tout s'arrête en sortant
        op(5, A); a = pg.evaluate(PIX); pg.wait_for_timeout(250); b = pg.evaluate(PIX); chk(a[0] > 3000 and a[1] != b[1], f'{T} décor animé {a} {b}')
        L, R = (120, 380, 150, 190), (1075, 380, 150, 190); pg.locator('.dfp').nth(0).click(); pg.wait_for_timeout(1500); l0, r0 = pg.evaluate(REG, L), pg.evaluate(REG, R); pg.locator('.dfp').nth(1).click(); pg.wait_for_timeout(1500); l1, r1 = pg.evaluate(REG, L), pg.evaluate(REG, R); chk(l0 > l1 * 1.5 and r1 > r0 * 1.5, f'{T} porte choisie plus vive {l0:.0f} {l1:.0f} {r0:.0f} {r1:.0f}')
        for k in ('Space', 'Tab', 'Escape'): pg.keyboard.press(k)
        pg.mouse.click(W / 2, 3); pg.wait_for_timeout(120); chk(pg.locator('.dfp').count() == 2, f'{T} ne se ferme pas par erreur')
        pg.reload(); pg.wait_for_timeout(350); pg.click('#cur'); pg.wait_for_timeout(300); chk([x['id'] for x in st()['ev']['o']] == ['moins', 'build'] and pg.locator('.dfp').count() == 2, f'{T} mêmes défis après rechargement, ouverts aussi par la game')
        # relever : une seule fois même en cliquant vite, contrainte appliquée
        pg.locator('.dfp').nth(1).click(); pg.evaluate("()=>{const b=document.getElementById('dOk');b.click();b.click();document.getElementById('dNo').click()}"); game('build'); r = st(); chk(r['ev']['st'] == 1 and r['ev']['d']['id'] == 'build' and r['gb']['g'] == 5 and r['gb']['b'] == r['ev']['d']['b'], f'{T} build tiré'); chk(r['ev']['d']['b'] in pg.inner_text('.arb'), f'{T} build annoncé')
        chk(pg.evaluate("()=>new Promise(f=>{let n=0;const o=CanvasRenderingContext2D.prototype.clearRect;CanvasRenderingContext2D.prototype.clearRect=function(){if(!this.canvas.isConnected)n++;return o.apply(this,arguments)};setTimeout(()=>{CanvasRenderingContext2D.prototype.clearRect=o;f(n)},350)})") == 0, f'{T} animation arrêtée')
        op(5, A); pg.locator('.dfp').nth(0).click(); pg.click('#dOk'); game('facile'); chk(st()['active'] == 'Jinx' and pg.locator('.pk[aria-pressed=true][data-c=Jinx]').count() == 1, f'{T} champion imposé')
        pg.click('#gW'); pg.wait_for_timeout(500); chk('Défi réussi' in pg.inner_text('#ovBody') or 'DÉFI RÉUSSI' in pg.inner_text('#ovBody').upper(), f'{T} réussi'); chk(st()['rerolls'] == 1, f'{T} +1 relance')
        op(5, A, bon={'bouclier': 0}); pg.locator('.dfp').nth(0).click(); pg.click('#dOk'); game('facile perdu'); pg.click('#gL'); pg.wait_for_timeout(350); pg.click('#ovBody button.defeat'); pg.wait_for_timeout(500); chk(st()['rerolls'] == -1, f'{T} −1 relance {st()["rerolls"]}')
        op(29, B); pg.locator('.dfp').nth(0).click(); pg.click('#dOk'); game('zéro victoire'); chk(st()['active'] in ('Ahri', 'Garen'), f'{T} champion sans victoire')
        op(5, A); pg.click('#dNo'); game('refus'); r = st(); chk(r['ev']['st'] == 1 and not r['ev'].get('d') and not r.get('gb') and not r['rerolls'] and pg.locator('.arb').count() == 0, f'{T} refus : rien ne change')
        pg.evaluate('close()'); pg.wait_for_timeout(200); chk(pg.locator('.evstep').count() == 0 and pg.locator('#cur.wait').count() == 0, f'{T} étape franchie')
        chk(not er, f'{T} erreurs {er[:2]}'); ctx.close()
    # clavier seul, mouvements réduits
    ctx = br.new_context(viewport={'width': 1920, 'height': 1080}, service_workers='block', reduced_motion='reduce'); srv.routes(ctx, ev=True); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(34, ev={'g': 35, 'k': 'defi', 'st': 0, 'o': A})); pg.reload(); pg.wait_for_timeout(350); pg.click('.evstep'); pg.wait_for_timeout(300)
    a = pg.evaluate(PIX); pg.wait_for_timeout(300); chk(a[0] > 3000 and a == pg.evaluate(PIX), 'mouvements réduits : décor fixe'); pg.focus('.dfp.p1'); pg.keyboard.press('Enter'); chk(pg.locator('.dfp.p1[aria-pressed=true]').count() == 1, 'choix au clavier'); pg.click('#dOk'); pg.wait_for_selector('#gW'); chk(True, 'mouvements réduits : game'); ctx.close()
    ctx = br.new_context(viewport={'width': 393, 'height': 851}, service_workers='block'); srv.routes(ctx, ev=True); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(4, ev={'g': 5, 'k': 'defi', 'st': 0, 'o': A})); pg.reload(); pg.wait_for_timeout(350); pg.click('#cur'); pg.wait_for_timeout(300); chk(pg.locator('.dfo').count() == 2 and pg.locator('.dfp').count() == 0, 'téléphone : ancienne fenêtre'); pg.locator('.dfo').nth(1).click(); pg.click('#dOk'); pg.wait_for_timeout(500); chk(pg.locator('#gW').count() == 1, 'téléphone : défi relevé'); br.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
