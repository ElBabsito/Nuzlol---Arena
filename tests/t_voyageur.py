# Voyageur sur PC (24/12) : balance, règles d'échange (poids, bonus, shiny), clic et glisser, animation, sauvegarde, neige, sans WebGL, mouvements réduits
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
for f, s in (('terre', (1344, 756)), ('neige', (1344, 756)), ('visages-terre', (528, 416)), ('visages-neige', (528, 416)), ('lanterne', None)):
    im = Image.open(os.path.join(srv.ROOT, f'img/renc/voyageur-{f}.webp')); chk((not s or im.size == s) and f"'{f}'" in SW, f'image {f} {im.size}')
T = ['Garen', 'Yasuo', 'Leona', 'Jinx', 'Brand']; VR = {'Thresh': {'k': 2, 's': 13, 'l': {'s': [13, 14, -1], 'e': ['machine', 'machine', None], 'n': 'x'}}, 'Lux': {'k': 0, 's': 0}, 'Ahri': {'k': 2, 's': 3, 'sh': 1, 'l': {'s': [3, 97, 16], 'e': ['feu', 'feu', 'machine'], 'n': 'y'}}}
def mk(g=7, team=T, ev=None, **k):
    log = []
    for i in range(1, g):
        log.append({'c': T[i % 5], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T[(i // 3) % 5], 'r': 'C', 't': 'x', 'h': i})
    log.reverse(); want = {'Garen': 3, 'Yasuo': 5, 'Leona': 0, 'Jinx': 2, 'Brand': 0}
    r = {'f2': 1, 'ev2': 1, 'n': 3, 'start': 'x', 'team': team, 'dead': [], 'active': team[0], 'wins': g - 1, 'losses': 0, 'caps': (g - 1) // 3, 'camps': [10, 20, 30, 40], 'camp': 9, 'log': log, 'build': {c: 'AP' for c in T}, 'rerolls': 2, 'top1': 0, 'bon': {'bouclier': 1}, 'skin': {'Garen': 22, 'Yasuo': 57},
         'pb': {c: want[c] - sum(1 for l in log if l['c'] == c and l['r'] == 'V') for c in T}, 'ev': ev or {'g': g, 'k': 'surp', 'st': 0, 's': 'voyageur', 'vo': ['Thresh', 'Lux', 'Ahri'], 'vr': VR, 'vb': {'Thresh': 'Tank', 'Lux': 'AP', 'Ahri': 'AP'}}}
    r.update(k); return r
GEO = """()=>{const o=[],R=e=>e.getBoundingClientRect(),A=s=>[...document.querySelectorAll(s)];A('.voK,.voX,.rcA button,.voL,.voP').forEach(e=>{const r=R(e);if(r.left<-1||r.right>innerWidth+1||r.bottom>innerHeight+1||r.top<-1)o.push('hors '+e.className)});
 A('.voK b,.voK small,.voX,.voP').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)o.push('coupé '+e.textContent)});A('.voN b').forEach(e=>{if(e.firstChild.scrollWidth>e.clientWidth+1)o.push('nom lanterne '+e.textContent)});
 const p=R(document.querySelector('.voP'));A('.voX').forEach(x=>{const r=R(x);if(r.left<p.right&&r.right>p.left&&r.top<p.bottom)o.push('bulle sur bonus')});return o}"""
NOGL = "(()=>{const o=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return k==='webgl'?null:o.call(this,k,...a)}})()"
with sync_playwright() as p:
    br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    def ouvre(W, H, init=None, block=None, **k):
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block', **k); srv.routes(ctx, ev=True); ctx.add_init_script('window.__nzSnd=[]')
        if init: ctx.add_init_script(init)
        if block: ctx.route(block, lambda r: r.abort())
        pg = ctx.new_page(); pg.er = []; pg.on('pageerror', lambda e: pg.er.append(str(e))); pg.goto(URL); return ctx, pg
    def op(pg, r, w=700): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(350); pg.click('.evstep'); pg.wait_for_selector('.rcY'); pg.wait_for_timeout(w)
    st = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    on = lambda pg: pg.is_enabled('#vGo'); jeu = lambda pg: pg.wait_for_selector('#gW', timeout=20000)
    for W, H in ((1280, 720), (1920, 1080), (2560, 1440)):
        ctx, pg = ouvre(W, H); N = f'{W}x{H}'
        for g, d in ((7, 'terre'), (34, 'neige')):
            op(pg, mk(g), 1500); chk(pg.locator('.voG.ok').count() == 1, f'{N} {d} image vivante'); chk(d in pg.get_attribute('.rcS', 'style'), f'{N} décor {d}'); g_ = pg.evaluate(GEO); chk(not g_, f'{N} {d} {g_}'); chk(not on(pg), f'{N} rien à échanger au départ')
        op(pg, mk(), 400)
        y = lambda i: pg.evaluate("i=>document.querySelectorAll('.voL')[i].getBoundingClientRect().top", i)
        pg.wait_for_timeout(2500); chk(y(1) - y(0) > 20 * H / 810, f'{N} penche à droite {y(0):.0f} {y(1):.0f}')
        pg.click('[data-t=Jinx]'); chk(not on(pg), f'{N} Aguerri contre Vétéran : trop léger'); chk(pg.inner_text('.v0 .voN').upper().split() == ['JINX', 'LÉGIONNAIRE'], f'{N} nom et rang dans la carte')
        pg.click('[data-b=relance]'); chk(on(pg) and pg.locator('.voZ').count() == 1, f'{N} relance : équilibre'); pg.wait_for_timeout(4500); [pg.wait_for_timeout(500) for _ in range(20) if abs(y(1) - y(0)) >= 6]; chk(abs(y(1) - y(0)) < 6, f'{N} perche droite {y(0):.0f} {y(1):.0f}'); g_ = pg.evaluate(GEO); chk(not g_, f'{N} {g_}')
        pg.click('.voZ', force=True); chk(not on(pg) and pg.locator('.voZ').count() == 0, f'{N} bonus retiré'); pg.click('[data-b=bouclier]'); chk(on(pg) and pg.is_disabled('[data-b=bouclier]'), f'{N} bouclier pèse 2, un seul en stock')
        pg.click('.voZ', force=True); pg.click('[data-t=Leona]'); pg.click('[data-b=relance]'); chk(not on(pg), f'{N} 1+1 < 3'); pg.click('[data-b=relance]'); chk(on(pg) and pg.is_disabled('[data-b=relance]'), f'{N} 1+2 = 3'); pg.click('.voZ', force=True); pg.click('.voZ', force=True)
        pg.click('[data-t=Garen]'); chk(on(pg), f'{N} même rang'); pg.click('[data-t=Yasuo]'); chk(on(pg), f'{N} rang au-dessus accepté'); pg.click('[data-t=Yasuo]'); chk(not on(pg), f'{N} recliquer enlève le champion')
        pg.click('[data-o=Ahri]'); pg.click('[data-t=Yasuo]'); [pg.click('[data-b=relance]') for _ in range(2)]; pg.click('[data-b=bouclier]'); chk(not on(pg), f'{N} shiny refusé contre un normal, même avec des bonus')
        # glisser
        op(pg, mk(), 1800); a, z = pg.locator('[data-t=Jinx]').bounding_box(), pg.locator('.v0 .voW').bounding_box(); pg.mouse.move(a['x'] + 20, a['y'] + 20); pg.mouse.down(); pg.mouse.move(a['x'] + 60, a['y'] - 60, steps=4); chk(pg.locator('.voD').count() == 1, f'{N} glissé visible'); pg.mouse.move(z['x'] + z['width'] / 2, z['y'] + z['height'] / 2, steps=6); pg.mouse.up(); chk(pg.get_attribute('[data-t=Jinx]', 'aria-pressed') == 'true' and pg.locator('.voD').count() == 0, f'{N} glisser jusqu’à la lanterne')
        a = pg.locator('[data-t=Leona]').bounding_box(); pg.mouse.move(a['x'] + 20, a['y'] + 20); pg.mouse.down(); pg.mouse.move(W / 2, H * .3, steps=5); pg.mouse.up(); chk(pg.get_attribute('[data-t=Jinx]', 'aria-pressed') == 'true', f'{N} lâché à côté : rien')
        # échange : une seule fois, sauvé tout de suite, animation puis game
        pg.click('[data-b=relance]'); pg.evaluate("()=>{const b=document.getElementById('vGo');b.click();b.click();document.getElementById('vNo').click()}"); r = st(pg)
        chk(r['team'] == ['Garen', 'Yasuo', 'Leona', 'Thresh', 'Brand'] and r['rerolls'] == 1 and r['bon'] == {'bouclier': 1} and r['voy'] == ['Jinx'] and r['ev']['st'] == 1, f'{N} échange fait une fois'); chk(r['pb']['Thresh'] == 3 and r['skin']['Thresh'] == 13 and r['lin']['Thresh']['s'][1] == 14 and r['evp']['Thresh'] == 3 and r['build']['Thresh'] == 'Tank', f'{N} arrive avec son rang'); chk([l['r'] for l in r['log'][:2]] == ['A', 'Y'], f'{N} journal')
        for k in ('Escape', 'Tab', 'Space'): pg.keyboard.press(k)
        jeu(pg); chk(pg.locator('.rcY').count() == 0 and pg.locator('.pk[data-c=Thresh]').count() == 1, f'{N} game ensuite'); pg.click('.pk[data-c=Thresh]'); pg.click('#gW'); pg.wait_for_timeout(500); chk(st(pg)['log'][0]['c'] == 'Thresh' and st(pg)['log'][0]['sk'] == 13, f'{N} joué avec son skin')
        op(pg, mk(shiny={'Jinx': 1})); pg.click('[data-o=Ahri]'); pg.click('[data-t=Jinx]'); chk(on(pg), f'{N} shiny contre shiny sans regarder le rang'); pg.click('#vGo'); r = st(pg); chk(r['shiny'].get('Ahri') and 'Ahri' in r['team'], f'{N} shiny reçu'); jeu(pg)
        op(pg, mk(shiny={'Leona': 1})); pg.click('[data-t=Leona]'); chk(on(pg), f'{N} un shiny vaut toutes les offres'); pg.click('#vNo'); r = st(pg); chk(r['team'] == T and r['ev']['st'] == 1, f'{N} refus'); jeu(pg); chk(not pg.er, f'{N} erreurs {pg.er[:2]}'); ctx.close()
    ctx, pg = ouvre(1920, 1080); op(pg, mk()); pg.click('[data-t=Garen]'); pg.click('#vGo'); pg.wait_for_timeout(600); pg.reload(); pg.wait_for_timeout(600); chk('Thresh' in st(pg)['team'] and pg.locator('.evstep').count() == 0, 'rechargé en plein échange : gardé')
    op(pg, mk(ev={'g': 7, 'k': 'surp', 'st': 0, 's': 'voyageur'})); v = st(pg)['ev']; pg.reload(); pg.wait_for_timeout(400); pg.click('.evstep'); pg.wait_for_selector('.rcY'); chk(st(pg)['ev'] == v, 'mêmes offres après rechargement')
    n = 0
    for i in range(20):  # offres : au moins une à portée, jamais plus d'un rang au-dessus
        tm = [T, ['Leona', 'Brand'], ['Jinx']][i % 3]; b = [3, 0, 1][i % 3]; op(pg, mk(team=tm, ev={'g': 7, 'k': 'surp', 'st': 0, 's': 'voyageur'}), 0); V = list(st(pg)['ev']['vr'].values()); n += len(V) == 3 and max(x['k'] for x in V) <= b + 1 and any(x['k'] <= b and not x.get('sh') for x in V) and all(bool(x.get('l')) == (x['k'] >= 2) for x in V)
    chk(n == 20, f'offres correctes {n}/20')
    for bad in ({'vo': ['Nimporte'], 'vr': {'Nimporte': {'k': 2}}, 'vb': {}}, {'vo': ['Lux'], 'vr': {'Lux': {'k': 99}}, 'vb': {}}, {'vo': ['Lux', 'Vi', 'Zed'], 'vb': {}}): op(pg, mk(ev={'g': 7, 'k': 'surp', 'st': 0, 's': 'voyageur', **bad}), 100); chk(pg.locator('[data-o]').count() == 3, f'offres abîmées ou anciennes : retirées {bad["vo"]}')
    op(pg, mk(team=['Garen'])); pg.click('[data-t=Garen]'); pg.click('#vGo'); chk(st(pg)['team'] == ['Thresh'], 'cordée d’un seul champion'); jeu(pg); chk(not pg.er, f'erreurs {pg.er[:2]}'); ctx.close()
    ctx, pg = ouvre(1920, 1080, init=NOGL); op(pg, mk()); pg.click('[data-t=Garen]'); pg.click('#vGo'); jeu(pg); chk('Thresh' in st(pg)['team'] and not pg.er, f'sans WebGL {pg.er[:2]}'); ctx.close()
    ctx, pg = ouvre(1920, 1080, block='**/img/renc/voyageur*'); op(pg, mk()); pg.click('[data-t=Garen]'); pg.click('#vGo'); jeu(pg); chk('Thresh' in st(pg)['team'] and not pg.er, 'images manquantes : jouable'); ctx.close()
    ctx, pg = ouvre(1920, 1080, block='**/lignees.json'); op(pg, mk(ev={'g': 7, 'k': 'surp', 'st': 0, 's': 'voyageur'}), 300); chk(pg.locator('[data-o]').count() == 3 and not pg.er, 'lignées absentes : jouable'); ctx.close()
    ctx, pg = ouvre(1920, 1080, reduced_motion='reduce'); op(pg, mk()); pg.click('[data-t=Garen]'); pg.click('#vGo'); jeu(pg); chk('Thresh' in st(pg)['team'] and not pg.er, 'mouvements réduits'); ctx.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
