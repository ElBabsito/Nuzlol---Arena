# Camp de base sur PC (22/12) : ouverture seule, feu lancé tout seul, échanges (toucher, glisser, doigt, place libre, pages), règles (compteurs, 5 au maximum), états des cartes, clavier, tailles d'écran, rechargement, passage PC <-> téléphone, tout s'arrête en sortant
import json, os
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'
T5 = ['Yasuo', 'Ahri', 'Garen', 'Jinx', 'Thresh']; RV = ['Lux', 'Darius', 'Braum', 'Ashe', 'Ekko', 'Leona', 'Vi', 'Zed', 'Lulu', 'AurelionSol']
def mk(team, res, n=40, **k):
    log = [{'c': 'Garen' if i < 7 else 'Ahri' if i < 9 else 'Zilean', 'r': 'V', 't': 'x', 'h': i + 1} for i in range(n)][::-1]
    r = {'f2': 1, 'n': 1, 'start': 'x', 'team': list(team), 'dead': [], 'wins': n, 'losses': 0, 'caps': n // 3, 'camps': [g for g in (10, 20, 30, 40) if g < n], 'reserve': list(res), 'rerolls': 0, 'top1': 0, 'log': log, 'active': team[0], 'build': {c: 'AP' for c in [*team, *res]}}
    r.update(k); return r
st = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
cls = lambda pg: pg.evaluate("document.getElementById('ovBody').className")
hid = lambda pg: pg.evaluate("document.getElementById('ov').hidden")
def put(pg, r):
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_selector('.cscr,.camp', timeout=5000); pg.wait_for_timeout(700)
C = lambda pg, c: (lambda q: (q['x'] + q['width'] / 2, q['y'] + q['height'] / 2))(pg.locator(f'.cpc[data-c={c}] .pnw').bounding_box())
def tap(pg, c): pg.click(f'.cpc[data-c={c}] .pnw'); pg.wait_for_timeout(80)
def drag(pg, a, xy, up=True):
    x, y = C(pg, a); pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 12, y + 4); pg.mouse.move(*xy, steps=8)
    if up: pg.mouse.up(); pg.wait_for_timeout(560)
vis = lambda pg: pg.evaluate("[...document.querySelectorAll('.cpc:not(.off)')].map(e=>e.dataset.c)")
GEO = """()=>{const W=innerWidth,H=innerHeight,q=s=>[...document.querySelectorAll(s)],R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
 const A=q('.cpc:not(.off),.cpe,#campGo,.cppg'),out=A.filter(e=>{const r=R(e);return r[0]<-1||r[1]<-1||r[2]>W+1||r[3]>H+1}).map(e=>e.className+(e.dataset.c||''));
 const hit=(a,b)=>{a=R(a);b=R(b);return a[0]<b[2]-1&&b[0]<a[2]-1&&a[1]<b[3]-1&&b[1]<a[3]-1},ov=[];A.forEach((a,i)=>A.slice(i+1).forEach(b=>hit(a,b)&&ov.push((a.dataset.c||a.className||a.id)+'/'+(b.dataset.c||b.className||b.id))));
 const nm=q('.cpc:not(.off)').filter(w=>{const t=R(w.querySelector('.pntx')),c=R(w);return t[0]<c[0]+2||t[2]>c[2]-2}).map(e=>e.dataset.c),b=R(q('.cpi')[0]);return {out,ov,nm,sw:document.documentElement.scrollWidth>W,bg:b[1]<=1&&b[3]>=H-1&&(b[0]<=1&&b[2]>=W-1||W/H>2.51)}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    def new(W, H, son=False, **k):
        ctx = b.new_context(viewport={'width': W, 'height': H}, service_workers='block', **k); srv.routes(ctx)
        if not son: ctx.add_init_script("if(!localStorage.getItem('nuzlocke-arena-opts'))localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        else: ctx.add_init_script('window.__nzSnd=[]')
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); return ctx, pg, er
    # ---- 1. tailles d'écran
    for W, H in [(1024, 600), (1024, 768), (1280, 720), (1280, 1024), (1366, 768), (1440, 900), (1920, 930), (1920, 1080), (2560, 1080), (2560, 1440), (3440, 1440)]:
        ctx, pg, er = new(W, H)
        for t, r in ((5, 10), (5, 3), (3, 1), (1, 7)):
            put(pg, mk(T5[:t], RV[-r:])); g = pg.evaluate(GEO); chk(cls(pg) == 'cscr' and not g['out'] and not g['ov'] and not g['nm'] and not g['sw'] and g['bg'], f'{W}x{H} {t}+{r} {g}')
            chk(pg.locator('.cpe').count() == 5 - t and len(vis(pg)) == t + min(r, 6) and pg.locator('.cppg').count() == (r > 6), f'{W}x{H} {t}+{r} compte')
            if (t, r) == (5, 10): pg.screenshot(path=f'{srv.SHOTS}/camp_{W}x{H}.png')
        chk(not er, f'{W}x{H} erreurs {er[:2]}'); ctx.close()
    ctx, pg, er = new(1920, 1080)
    # à l'ouverture, les cartes sont déjà à leur place (elles ne partent pas du coin)
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(T5, RV)); pg.reload(); pg.wait_for_selector('.cscr'); q = C(pg, 'Lux'); pg.wait_for_timeout(700); w = C(pg, 'Lux'); chk(abs(q[0] - w[0]) < 3 and abs(q[1] - w[1]) < 3, f'cartes posées dès l’ouverture {q} {w}')
    # ---- 2. échanges
    put(pg, mk(T5, RV, fz={'Jinx': 2, 'Ahri': 2}, idle={'Jinx': 3, 'Thresh': 8}, ko={}))
    tap(pg, 'Lux'); chk('sel' in pg.get_attribute('.cpc[data-c=Lux]', 'class') and pg.locator('.cpc.cib').count() == 5, 'Lux prise, 5 cibles'); tap(pg, 'Lux'); chk(pg.locator('.cpc.sel,.cpc.cib').count() == 0, 'reposée')
    tap(pg, 'Lux'); tap(pg, 'Darius'); chk(pg.get_attribute('.cpc.sel', 'data-c') == 'Darius' and st(pg)['reserve'] == RV, 'réserve puis réserve : change de choix')
    pg.keyboard.press('Escape'); chk(pg.locator('.cpc.sel').count() == 0 and cls(pg) == 'cscr', 'Échap repose la carte, camp ouvert')
    tap(pg, 'Lux'); tap(pg, 'Jinx'); pg.wait_for_timeout(500); r = st(pg); chk(r['team'][3] == 'Lux' and r['reserve'][0] == 'Jinx' and sorted(r['team'] + r['reserve']) == sorted(T5 + RV), 'toucher : Lux ↔ Jinx')
    chk('Jinx' not in r['fz'] and 'Jinx' not in r['idle'] and r['fz']['Ahri'] == 2 and r['idle']['Thresh'] == 8, 'compteurs de Jinx à 0, autres gardés'); chk('hot' not in pg.get_attribute('.cpc[data-c=Jinx] .pnw', 'class'), 'carte de Jinx redessinée')
    tap(pg, 'Yasuo'); tap(pg, 'Darius'); pg.wait_for_timeout(500); r = st(pg); chk(r['team'][0] == 'Darius' and r['reserve'][1] == 'Yasuo' and r['active'] in r['team'], 'dans l’autre sens, champion actuel toujours dans la cordée')
    drag(pg, 'Braum', C(pg, 'Garen')); r = st(pg); chk(r['team'][2] == 'Braum' and r['reserve'][2] == 'Garen', 'glisser : Braum ↔ Garen')
    drag(pg, 'Thresh', C(pg, 'Ashe')); r = st(pg); chk(r['team'][4] == 'Ashe' and r['reserve'][3] == 'Thresh' and 'Thresh' not in r['idle'], 'glisser vers la tente'); chk(pg.locator('.cpc[data-c=Thresh] .png.d').count() == 0, 'Thresh n’est plus délaissé')
    a = st(pg); drag(pg, 'Ashe', (960, 60)); drag(pg, 'Ekko', C(pg, 'Leona')); chk(st(pg) == a and pg.locator('.cpc.drag,.cpc.sel,.sur').count() == 0, 'lâchée à côté ou sur la réserve : rien ne change')
    drag(pg, 'Ahri', C(pg, 'Lux')); chk(st(pg)['team'][3] == 'Ahri' and st(pg)['fz'].get('Ahri') == 2, 'dans la cordée : change de place, fatigue gardée')
    pg.click('.cppg [data-p="1"]'); pg.wait_for_timeout(300); chk(set(vis(pg)) == set(st(pg)['team']) | {'Vi', 'Zed', 'Lulu', 'AurelionSol'} and pg.is_disabled('.cppg [data-p="1"]'), 'page 2')
    drag(pg, 'Zed', C(pg, 'Ashe')); chk('Zed' in st(pg)['team'], 'échange depuis la page 2')
    n = pg.locator('.cppg [data-p="-1"]').bounding_box(); drag(pg, 'Zed', (n['x'] + 10, n['y'] + 10), up=False); pg.wait_for_timeout(700); chk(pg.inner_text('.cppg span') == '1 / 2', 'carte tenue sur la flèche : la page tourne'); pg.mouse.move(*C(pg, 'Leona'), steps=6); pg.mouse.up(); pg.wait_for_timeout(560); chk('Leona' in st(pg)['team'] and 'Zed' in st(pg)['reserve'], 'puis échange')
    # ---- 3. places libres
    put(pg, mk(T5[:2], RV[:7])); chk(pg.locator('.cppg').count() == 1, '7 en réserve : 2 pages')
    tap(pg, 'Ahri'); pg.locator('.cpe').first.click(); chk(st(pg)['team'] == T5[:2], 'cordée → place libre : rien'); pg.keyboard.press('Escape')
    tap(pg, 'Lux'); chk(pg.locator('.cpe.cib').count() == 3, 'places libres signalées'); pg.locator('.cpe').first.click(); pg.wait_for_timeout(500); chk(st(pg)['team'] == [*T5[:2], 'Lux'] and pg.locator('.cppg').count() == 0, 'toucher : Lux rejoint, plus qu’une page')
    q = pg.locator('.cpe').last.bounding_box(); drag(pg, 'Vi', (q['x'] + 30, q['y'] + 30)); drag(pg, 'Zed', C(pg, 'Lux')) if 'Zed' in vis(pg) else None; chk('Vi' in st(pg)['team'] and len(st(pg)['team']) == 4, 'glisser : Vi rejoint')
    q = pg.locator('.cpe').last.bounding_box(); drag(pg, 'Ashe', (q['x'] + 30, q['y'] + 30)); chk(len(st(pg)['team']) == 5 and pg.locator('.cpe').count() == 0, '5 au maximum')
    # ---- 4. états des cartes, surnom, skin
    put(pg, mk(T5, RV[:3], shiny={'Ahri': 1, 'Lux': 1}, skin={'Yasuo': 2}, nick={'Yasuo': 'Le vent du nord !'}, fz={'Jinx': 2, 'Yasuo': 1}, ko={'Jinx': 1}, idle={'Thresh': 8})); k = lambda c: set(pg.get_attribute(f'.cpc[data-c={c}] .pnw', 'class').split())
    chk('shy' in k('Ahri') and 'shy' in k('Lux') and 'leg' in k('Garen') and 'ko' in k('Jinx') and 'hot' in k('Yasuo') and 'sul' in k('Thresh'), 'shiny, légende, épuisé, fatigué, délaissé')
    chk(pg.inner_text('.cpc[data-c=Yasuo] .pntx') == 'Le vent du nord !' and 'skins/p/Yasuo_2.webp' in pg.evaluate("document.querySelector('.cpc[data-c=Yasuo] .pni').style.backgroundImage") and not pg.evaluate(GEO)['nm'], 'surnom long et skin porté'); chk(pg.locator('.cscr .bp').count() == 0 and 'Camp de base' not in pg.inner_text('.cscr'), 'ni build ni titre')
    chk(pg.get_attribute('.cpc[data-c=Lux] .pnw', 'aria-label').endswith('en réserve') and pg.get_attribute('.cpc[data-c=Garen] .pnw', 'aria-label').endswith('dans la cordée'), 'libellés'); pg.screenshot(path=srv.SHOTS + '/camp_etats.png')
    # ---- 5. clavier, rechargement, sortie
    for key in ('Tab', 'Space', 'Escape'): pg.keyboard.press(key)
    chk(cls(pg) == 'cscr' and not hid(pg), 'ne se ferme pas au clavier'); pg.focus('.cpc[data-c=Lux] .pnw'); pg.keyboard.press('Enter'); pg.focus('.cpc[data-c=Garen] .pnw'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500); chk('Lux' in st(pg)['team'], 'échange au clavier (Entrée)')
    a = st(pg)['team']; pg.reload(); pg.wait_for_selector('.cscr'); pg.wait_for_timeout(500); chk(pg.evaluate("[...document.querySelectorAll('.cpc[data-z=t]')].map(e=>e.dataset.c)") == a, 'rechargé : même cordée')
    px = lambda: pg.evaluate("[...document.getElementById('cpF').getContext('2d').getImageData(200,200,100,150).data].reduce((a,x)=>a+x,0)"); a = px(); pg.wait_for_timeout(250); chk(a > 0 and px() != a, 'flammes animées'); pg.wait_for_timeout(1); chk(pg.evaluate("new Promise(r=>{let n=0;const t=setInterval(()=>{if(document.querySelector('.cpst i')){clearInterval(t);r(true)}if(++n>50){clearInterval(t);r(false)}},100)})"), 'une étoile scintille')
    pg.click('#campGo'); pg.wait_for_timeout(400); chk(hid(pg) and 40 in st(pg)['camps'] and pg.locator('#cpF').count() == 0, 'ascension reprise, animation arrêtée'); pg.keyboard.press('Tab'); pg.wait_for_timeout(250); chk(cls(pg) == 'pscr' and pg.locator('.pnw').count() == 5, 'Panorama marche ensuite')
    pg.reload(); pg.wait_for_timeout(900); chk(hid(pg), 'le camp ne revient pas')
    # ---- 6. réserve vide : étape sautée
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(T5, [])); pg.reload(); pg.wait_for_timeout(1000); chk(cls(pg) != 'cscr', 'réserve vide : pas de camp')
    # ---- 7. PC <-> téléphone
    put(pg, mk(T5, RV[:4])); pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(500); chk(cls(pg) == 'camp' and pg.locator('.cm[data-z=r]').count() == 4 and pg.locator('#cpF').count() == 0, 'téléphone : ancien écran')
    pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(500); chk(cls(pg) == 'cscr' and not pg.evaluate(GEO)['out'], 'retour PC'); chk(not er, f'erreurs {er[:3]}'); ctx.close()
    # ---- 8. doigt (PC tactile)
    ctx, pg, er = new(1440, 900, has_touch=True); put(pg, mk(T5, RV[:4])); cd = ctx.new_cdp_session(pg); (x, y), (X, Y) = C(pg, 'Lux'), C(pg, 'Yasuo')
    T = lambda k, *a: cd.send('Input.dispatchTouchEvent', {'type': k, 'touchPoints': [{'x': a[0], 'y': a[1]}] if a else []}); T('touchStart', x, y); [T('touchMove', x + (X - x) * i / 8, y + (Y - y) * i / 8) for i in range(1, 9)]; T('touchEnd'); pg.wait_for_timeout(600); chk(st(pg)['team'][0] == 'Lux', 'glisser au doigt'); chk(not er, f'erreurs {er}'); ctx.close()
    # ---- 9. son : le feu se lance tout seul, s'arrête en sortant
    ctx, pg, er = new(1440, 900, son=True); r = mk(T5, RV[:4], 39); pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(1200)
    pg.click('#cur'); pg.wait_for_timeout(300); pg.click('.pk[data-c=Yasuo]') if pg.locator('.pk[data-c=Yasuo]').count() else None; pg.click('#gW'); pg.wait_for_selector('.cscr', timeout=5000); pg.wait_for_timeout(900); nm = [x[0] for x in pg.evaluate('__nzSnd')]; chk('camp' in nm and 'feu' in nm and nm.index('camp') < nm.index('feu'), f'game 40 gagnée : camp ouvert, annonce puis feu {nm}')
    pg.evaluate('__nzSnd.length=0'); tap(pg, 'Lux'); tap(pg, 'Ahri'); pg.wait_for_timeout(300); chk([x[0] for x in pg.evaluate('__nzSnd')] == ['tap', 'swap'], 'sons de l’échange'); pg.evaluate('__nzSnd.length=0'); pg.click('#campGo'); pg.wait_for_timeout(500); chk('-feu' in [x[0] for x in pg.evaluate('__nzSnd')], 'feu éteint en sortant'); chk(not er, f'erreurs {er}'); ctx.close()
    # ---- 10. animations réduites
    ctx, pg, er = new(1440, 900, reduced_motion='reduce'); put(pg, mk(T5, RV[:4])); chk(pg.evaluate("[...document.getElementById('cpF').getContext('2d').getImageData(200,200,100,150).data].some(x=>x)") and pg.locator('.cpst i').count() == 0, 'animations réduites : feu fixe'); chk(not er, f'erreurs {er}'); ctx.close()
    # ---- 11. feu peint (26/12) : image chargée, échange = le feu s'emballe puis se calme, choix seul = non, sans carte graphique = flamme fixe et étincelles, tout s'éteint en sortant
    LUM = "()=>{const d=document.getElementById('cpF').getContext('2d').getImageData(120,120,260,130).data;let s=0;for(let i=0;i<d.length;i+=4)s+=d[i+3];return s/1e4}"
    moy = lambda pg, n=6: sum(pg.evaluate(LUM) for _ in range(n) if not pg.wait_for_timeout(70)) / n
    for gl in (True, False):
        for W, H in ([(1366, 768), (1600, 900), (1920, 1080)] if gl else [(1440, 900)]):
            ctx, pg, er = new(W, H)
            pg.add_init_script("(()=>{const o=HTMLCanvasElement.prototype.getContext;window.__gl=[];HTMLCanvasElement.prototype.getContext=function(k,...a){if(k==='webgl'&&%s)return null;const c=o.call(this,k,...a);if(k==='webgl'&&c)window.__gl.push(c);return c}})()" % ('false' if gl else 'true'))
            rq = []; pg.on('response', lambda q: 'camp-feu-v1' in q.url and rq.append(q.status)); put(pg, mk(T5, RV[:4])); pg.wait_for_timeout(1500)
            chk(rq == [200], f'{W} flamme peinte chargée {rq}'); a = moy(pg); chk(a > 20, f'{W} flamme visible {a:.0f}'); tap(pg, 'Lux'); b0 = moy(pg); tap(pg, 'Ahri'); pg.wait_for_timeout(150); c = moy(pg); pg.wait_for_timeout(5000); d = moy(pg)
            chk(c > b0 * 1.1, f'{W} échange : le feu s’emballe {a:.0f} {b0:.0f} {c:.0f}'); chk(d < c, f'{W} puis se calme {c:.0f} {d:.0f}')
            pg.click('#campGo'); pg.wait_for_timeout(500); chk(not gl or pg.evaluate('__gl.length>0&&__gl.every(c=>c.isContextLost())'), f'{W} feu libéré en sortant'); chk(not er, f'erreurs {er}'); ctx.close()
print(f'{ok} OK, {fail} ÉCHEC'); raise SystemExit(1 if fail else 0)
