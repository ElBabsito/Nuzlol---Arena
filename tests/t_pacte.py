# Pacte animé sur PC (24/12) : flammes peintes qui ondulent (img/renc/pacte-feu-*.webp), étincelles, flash des yeux, sceau puis écran de la game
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
for f, s in (('pacte-terre', (1344, 756)), ('pacte-neige', (1344, 756)), ('pacte-feu-terre', (600, 380)), ('pacte-feu-neige', (600, 380)), ('pacte-yeux', (416, 136))):
    chk(Image.open(os.path.join(srv.ROOT, f'img/renc/{f}.webp')).size == s and f'img/renc/{f}.webp' in SW, f'image {f}')
chk(os.path.exists(os.path.join(srv.ROOT, 'snd/pacte.mp3')) and "'pacte'" in SW, 'son hors connexion')
T4 = ['Mordekaiser', 'Ahri', 'Garen', 'Jinx']; O = [{'k': 'bouclier', 'p': 'epuis', 'c': 'Ahri'}, {'k': 'relance', 'p': 'fatigue'}, {'k': 'grace', 'p': 'maigre'}]
def mk(g):
    log = []
    for i in range(1, g):
        log.append({'c': T4[i % 4], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T4[(i // 3) % 4], 'r': 'C', 't': 'x', 'h': i})
    log.reverse(); return {'f2': 1, 'n': 3, 'start': 'x', 'team': T4, 'dead': [], 'active': T4[0], 'wins': g - 1, 'losses': 0, 'caps': (g - 1) // 3, 'camps': [10, 20, 30, 40], 'camp': 9, 'log': log, 'build': {c: 'AP' for c in T4}, 'rerolls': 0, 'top1': 0, 'ev': {'g': g, 'k': 'pact', 'st': 0, 'o': O}}
SUM = "([x,y,w,h])=>{const d=document.querySelector('.rcC').getContext('2d').getImageData(x,y,w,h).data;let s=0,q=0;for(let i=0;i<d.length;i+=4){const v=(d[i]+d[i+1]+d[i+2])*d[i+3]/255;s+=v;q=(q*31+d[i]+d[i+3]*7)>>>0}return [s/(w*h),q]}"
FL, FR, EY = (240, 260, 110, 150), (1000, 260, 110, 150), (610, 205, 125, 60)
NOGL = "(()=>{const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return k==='webgl'?null:o.call(this,k,...a)}})()"
SPY = "window.__nzSnd=[];(()=>{const o=HTMLCanvasElement.prototype.getContext;window.__gl=[];HTMLCanvasElement.prototype.getContext=function(k,...a){const g=o.call(this,k,...a);if(k==='webgl'&&g&&!window.__gl.includes(g))window.__gl.push(g);return g}})()"
with sync_playwright() as p:
    br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    def ouvre(W, H, init=None, block=None, **k):
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block', **k); srv.routes(ctx, ev=True); ctx.add_init_script(SPY)
        if init: ctx.add_init_script(init)
        pg = ctx.new_page(); pg.er = []; pg.on('pageerror', lambda e: pg.er.append(str(e)))
        if block: ctx.route(block, lambda r: r.abort())
        pg.goto(URL); return ctx, pg
    def op(pg, g=8, w=900): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(g)); pg.reload(); pg.wait_for_timeout(350); pg.click('.evstep'); pg.wait_for_selector('.rcC'); pg.wait_for_timeout(w)
    st = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    bas = "()=>document.getElementById('ovBody').classList.contains('go')"
    for W, H in [(1024, 600), (1280, 720), (1280, 1024), (1440, 900), (1920, 1080), (2560, 1080), (2560, 1440)]:
        ctx, pg = ouvre(W, H); T = f'{W}x{H}'
        for g, d in ((8, 'terre'), (32, 'neige')):
            op(pg, g); a, b = pg.evaluate(SUM, FL), pg.evaluate(SUM, FR); pg.wait_for_timeout(300); a2, b2 = pg.evaluate(SUM, FL), pg.evaluate(SUM, FR)
            chk(a[0] > 8 and b[0] > 8, f'{T} {d} flammes visibles {a[0]:.0f} {b[0]:.0f}'); chk(a[1] != a2[1] and b[1] != b2[1], f'{T} {d} flammes vivantes')
            r = pg.evaluate("()=>{const f=s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.width,r.height].map(Math.round)};return [f('.rcC'),f('.rcS')]}"); chk(r[0] == r[1], f'{T} {d} toile calée sur l’image {r}')
            # changement de pacte : flammes et yeux plus forts, puis retour au calme
            e0 = pg.evaluate(SUM, EY)[0]; pg.locator('.rco').nth(1).click(); mx = my = 0
            for _ in range(7): pg.wait_for_timeout(70); mx = max(mx, pg.evaluate(SUM, FL)[0]); my = max(my, pg.evaluate(SUM, EY)[0])
            chk(mx > a[0] * 1.15, f'{T} {d} flammes qui montent {a[0]:.0f} {mx:.0f}'); chk(my > max(e0, 5) * 1.5, f'{T} {d} yeux qui s’illuminent {e0:.0f} {my:.0f}')
            calme = False
            for _ in range(28):  # machine de test sans carte graphique : images lentes, donc temps de jeu ralenti
                pg.wait_for_timeout(250); calme = calme or pg.evaluate(SUM, EY)[0] < my * .35
            chk(calme, f'{T} {d} yeux revenus au calme')
        # sceller : une seule fois même en cliquant partout, son, état sauvé tout de suite, animation, game
        pg.evaluate('window.__nzSnd.length=0'); pg.evaluate("()=>{const b=document.getElementById('pOk');b.click();b.click();document.getElementById('pNo').click();document.querySelectorAll('.rco')[2].click()}"); r = st(pg)
        chk(r['ev']['st'] == 1 and r['ev']['x']['k'] == 'relance' and r['rerolls'] == 1, f'{T} scellé une seule fois'); chk(pg.evaluate(bas), f'{T} animation lancée')
        pg.wait_for_timeout(1050); s = pg.evaluate(SUM, (590, 335, 164, 164)); chk(s[0] > 60, f'{T} éclat du sceau {s[0]:.0f}')
        for k in ('Escape', 'Tab', 'Space'): pg.keyboard.press(k)
        pg.wait_for_selector('#gW', timeout=8000); pg.wait_for_timeout(150); chk(pg.locator('.rco').count() == 0 and pg.locator('.arn').count() == 1 and not pg.evaluate(bas) and pg.locator('.arb').count() == 1, f'{T} écran de la game propre'); chk(st(pg)['rerolls'] == 1, f'{T} une seule relance')
        chk([x[0] for x in pg.evaluate('window.__nzSnd')].count('pacte') <= 1, f'{T} son joué une fois')
        n = "()=>new Promise(f=>{let n=0;const o=CanvasRenderingContext2D.prototype.clearRect;CanvasRenderingContext2D.prototype.clearRect=function(){n++;return o.apply(this,arguments)};setTimeout(()=>{CanvasRenderingContext2D.prototype.clearRect=o;f(n)},400)})"
        chk(pg.evaluate("()=>window.__gl.every(g=>g.isContextLost())"), f'{T} carte graphique libérée'); pg.evaluate('close()'); pg.wait_for_timeout(200); chk(pg.locator('.evstep').count() == 0, f'{T} étape franchie')
        op(pg); pg.click('#pNo'); pg.wait_for_selector('#gW', timeout=8000); r = st(pg); chk(r['ev']['st'] == 1 and not r['ev'].get('x') and not r['rerolls'], f'{T} refus'); chk(pg.evaluate("()=>window.__gl.every(g=>g.isContextLost())"), f'{T} refus : libérée')
        chk(not pg.er, f'{T} erreurs {pg.er[:2]}'); ctx.close()
    # rechargement en plein sceau
    ctx, pg = ouvre(1920, 1080); op(pg); pg.click('#pOk'); pg.wait_for_timeout(700); pg.reload(); pg.wait_for_timeout(500); r = st(pg); chk(r['bon'] == {'bouclier': 1} and pg.locator('.evstep').count() == 0, 'rechargement pendant le sceau : pacte gardé'); pg.click('#cur'); pg.wait_for_selector('#gW'); chk(True, 'game ouverte')
    # 20 ouvertures de suite : toujours des flammes (limite de contextes du navigateur)
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(8)); pg.reload(); pg.wait_for_timeout(300)
    for i in range(20): pg.evaluate('openPact()'); pg.wait_for_timeout(120); pg.evaluate('close()'); pg.wait_for_timeout(260)
    pg.evaluate('openPact()'); pg.wait_for_timeout(900); a = pg.evaluate(SUM, FL); pg.wait_for_timeout(300); chk(a[0] > 8 and a[1] != pg.evaluate(SUM, FL)[1], '20 ouvertures : flammes toujours là'); chk(not pg.er, f'erreurs {pg.er[:2]}'); ctx.close()
    # sans WebGL : flammes peintes fixes, le reste marche
    ctx, pg = ouvre(1920, 1080, init=NOGL); op(pg); chk(pg.evaluate(SUM, FL)[0] > 8, 'sans WebGL : flammes visibles'); pg.click('#pOk'); pg.wait_for_selector('#gW', timeout=8000); chk(not pg.er, f'sans WebGL : erreurs {pg.er[:2]}'); ctx.close()
    # images d'effets manquantes : le pacte reste jouable
    ctx, pg = ouvre(1920, 1080, block='**/img/renc/pacte-[fy]*'); op(pg); pg.click('#pOk'); pg.wait_for_selector('#gW', timeout=8000); chk(not pg.er and st(pg)['bon'] == {'bouclier': 1}, 'images manquantes : jouable'); ctx.close()
    # mouvements réduits : décor fixe, pas d'animation du sceau
    ctx, pg = ouvre(1920, 1080, reduced_motion='reduce'); op(pg); a = pg.evaluate(SUM, FL); pg.wait_for_timeout(300); chk(a[0] > 8 and a == pg.evaluate(SUM, FL), 'mouvements réduits : fixe'); pg.click('#pOk'); chk(not pg.evaluate(bas), 'mouvements réduits : pas de plongée'); pg.wait_for_selector('#gW', timeout=1500); chk(not pg.er, 'mouvements réduits : erreurs'); ctx.close()
    # téléphone : ancienne fenêtre
    ctx, pg = ouvre(393, 851, is_mobile=True, has_touch=True); pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(8)); pg.reload(); pg.wait_for_timeout(400); pg.evaluate('openPact()'); pg.wait_for_timeout(200); chk(pg.locator('.pof').count() == 3 and pg.locator('.rcC').count() == 0, 'téléphone inchangé'); ctx.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
