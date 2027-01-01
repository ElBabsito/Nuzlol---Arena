# Rencontres sur PC (23/12) : étape entre deux games, écran plein écran du pacte (décor terre / neige), choix acté puis écran de la game ; surprises en fenêtre (Défi : voir t_defi) ; téléphone inchangé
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
for d in ('terre', 'neige'): chk(Image.open(os.path.join(srv.ROOT, f'img/renc/pacte-{d}.webp')).size == (1344, 756), f'décor {d}'); chk(f'img/renc/pacte-{d}.webp' in open(os.path.join(srv.ROOT, 'sw.js')).read(), f'décor {d} hors connexion')
T4 = ('Mordekaiser', 'Ahri', 'Garen', 'Jinx')
def mk(g, **kw):
    log = []
    for i in range(1, g + 1):
        log.append({'c': T4[i % 4], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T4[(i // 3) % 4], 'r': 'C', 't': 'x', 'h': i})
    log.reverse(); r = {'f2': 1, 'n': 3, 'start': 'x', 'team': list(T4), 'dead': [], 'active': T4[0], 'wins': g, 'losses': 0, 'caps': g // 3, 'camps': [10, 20, 30, 40], 'camp': 9, 'log': log, 'build': {c: 'AP' for c in T4}, 'rerolls': 0, 'top1': 0}; r.update(kw); return r
O = [{'k': 'bouclier', 'p': 'epuis', 'c': 'Ahri'}, {'k': 'relance', 'p': 'fatigue'}, {'k': 'grace', 'p': 'maigre'}]
O2 = [{'k': 'etendard', 'p': 'dette'}, {'k': 'grace', 'p': 'impose', 'c': 'Jinx'}, {'k': 'choix', 'p': 'epuis', 'c': 'Garen'}]
GEO = """()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]});const over=[];document.querySelectorAll('.rco,.rco span,.rcX').forEach(e=>{if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1)over.push(e.className+' '+e.innerText)});
 return {T:q('.rcT h2'),X:q('.rcX'),I:q('.rcI svg'),O:q('.rco'),A:q('.rcA button'),over}}"""
def hit(a, b): return a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1
with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(1024, 600), (1280, 720), (1280, 1024), (1440, 900), (1920, 1080), (2560, 1080), (2560, 1440)]:
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(ctx, ev=True); ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); T = f'{W}x{H}'
        def put(r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(350)
        st = lambda: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
        # tout le sentier : l'étape ne cache ni le dernier champion, ni la game suivante
        for g in range(1, 49):
            if (g + 1) % 3 == 0 or W not in (1024, 1440, 2560): continue
            put(mk(g)); r = pg.evaluate("""()=>{const c=e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};const s=document.querySelector('.evstep'),n=document.querySelector('#cur'),l=[...document.querySelectorAll('.med.nd')].pop();return {s:s&&c(s),n:c(n),l:l&&c(l),w:n.classList.contains('wait')}}""")
            chk(bool(r['s']) and r['w'], f'{T} avant la game {g + 1} : une étape, game en attente')
            if r['s']:
                d = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
                chk(d(r['s'], r['n']) > 34 and d(r['s'], r['l']) > 34, f"{T} game {g + 1} : étape dégagée {d(r['s'], r['n']):.0f} {d(r['s'], r['l']):.0f}")
        for g in (2, 5, 8): put(mk(g)); chk(pg.locator('.evstep').count() == 0 and pg.locator('#cur.wait').count() == 0, f'{T} round de capture {g + 1} : pas d’étape')
        # pacte : décor, mise en page, tous les textes
        for g, o, dec in ((2, O, 'terre'), (26, O2, 'terre'), (32, O2, 'neige'), (44, O, 'neige')):
            put(mk(g - 1, ev={'g': g, 'k': 'pact', 'st': 0, 'o': o})); pg.click('.evstep'); pg.wait_for_timeout(350)
            chk(f'pacte-{dec}' in pg.eval_on_selector('.rcS', 'e=>getComputedStyle(e).backgroundImage'), f'{T} game {g} : décor {dec}'); chk(pg.inner_text('.rcT').strip().lower() == 'scelle un pacte', f'{T} titre seul')
            for i in range(3):
                pg.locator('.rco').nth(i).click(); pg.wait_for_timeout(60); G = pg.evaluate(GEO); chk(not G['over'], f"{T} textes qui débordent {G['over']}")
                al = G['T'] + G['X'] + G['I'] + G['O'] + G['A']; chk(all(b[0] >= -1 and b[1] >= -1 and b[2] <= W + 1 and b[3] <= H + 1 for b in al), f'{T} choix {i} : tout dans l’écran')
                chk(not any(hit(x, y) for x in G['X'] for y in G['I'] + G['O']) and not any(hit(x, y) for x in G['I'] for y in G['O']), f'{T} choix {i} : rien ne se chevauche'); a, b = G['A']; chk(abs((a[2] - a[0]) - (b[2] - b[0])) < 1.5, f'{T} boutons de même largeur')
                chk(pg.locator('.rco[aria-pressed=true]').count() == 1 and pg.locator('.rco').nth(i).get_attribute('aria-pressed') == 'true', f'{T} choix {i} en avant')
            if W in (1280, 1920): pg.screenshot(path=f'{srv.SHOTS}/renc_{W}x{H}_{g}.png')
        pg.keyboard.press('Escape'); pg.mouse.click(5, 5); pg.wait_for_timeout(150); chk(pg.locator('.rco').count() == 3, f'{T} ne se ferme pas par erreur')
        pg.reload(); pg.wait_for_timeout(350); pg.click('#cur'); pg.wait_for_timeout(300); chk(pg.eval_on_selector_all('.rco', 'e=>e.map(x=>x.dataset.k)') == [x['k'] for x in O], f'{T} mêmes pactes après rechargement, ouverts aussi par la game')
        # sceller, refuser
        pg.locator('.rco').nth(1).click(); pg.click('#pOk'); pg.wait_for_selector('#gW', timeout=8000); pg.wait_for_timeout(200); r = st(); chk(r['rerolls'] == 1 and all(r['fz'][c] == 1 for c in T4) and r['ev']['st'] == 1, f'{T} relance contre fatigue'); chk(pg.locator('#gW').count() == 1 and pg.locator('.flm.fl1').count() >= 4, f'{T} écran de la game ouvert, flammes')
        pg.evaluate('close()'); pg.wait_for_timeout(300); chk(pg.locator('.evstep').count() == 0 and pg.locator('#cur.wait').count() == 0, f'{T} étape franchie, game allumée')
        put(mk(7, ev={'g': 8, 'k': 'pact', 'st': 0, 'o': O})); pg.click('.evstep'); pg.wait_for_timeout(300); pg.click('#pNo'); pg.wait_for_timeout(500); r = st(); chk(not r['rerolls'] and not r.get('bon') and not r.get('fz') and pg.locator('#gW').count() == 1 and pg.locator('.arb').count() == 0, f'{T} refus : rien ne change')
        put(mk(7, ev={'g': 8, 'k': 'pact', 'st': 0, 'o': O})); pg.click('.evstep'); pg.wait_for_timeout(300); pg.click('#pOk'); pg.wait_for_selector('#gW', timeout=8000); pg.wait_for_timeout(200); r = st(); chk(r['bon'] == {'bouclier': 1} and r['fz'] == {'Ahri': 2} and pg.locator('.pk[data-c=Ahri] .fl2').count() == 1, f'{T} coup de chaud')
        pg.click('.pk[data-c=Ahri]'); chk('Encore une game et elle sera surmenée' in pg.inner_text('.arc[data-c=Ahri] .ars i'), f'{T} avertissement')
        # défi, surprises : même étape
        put(mk(4)); pg.click('.evstep'); pg.wait_for_timeout(300); chk(pg.locator('.dfp').count() >= 1, f'{T} défi'); pg.click('#dNo'); pg.wait_for_timeout(400); chk(pg.locator('#gW').count() == 1, f'{T} défi refusé : game')
        for _ in range(4): put(mk(6)); pg.click('.evstep'); pg.wait_for_timeout(400); chk(pg.locator('#gW').count() == 1 or pg.locator('#vNo').count() == 1 or pg.locator('#mGo').count() == 1 or pg.locator('#mkP').count() == 1, f'{T} surprise'); pg.evaluate('close()')
        chk(not er, f'{T} erreurs {er[:2]}'); ctx.close()
    ctx = br.new_context(viewport={'width': 393, 'height': 851}, service_workers='block'); srv.routes(ctx, ev=True); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", mk(7)); pg.reload(); pg.wait_for_timeout(350)
    chk(pg.locator('.evstep').count() == 0 and pg.locator('.evbig').count() == 1, 'téléphone : montagne inchangée'); pg.click('#cur'); pg.wait_for_timeout(300); chk(pg.locator('.pof').count() == 3, 'téléphone : fenêtre du pacte'); br.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
