# 2 starters : 1er choisi parmi 3, 2e parmi 3 NOUVEAUX champions (aucun de la 1re rangée), écran « Ta cordée », puis la run commence
# avec les 2 ; annulation à chaque écran ; game 1 au choix entre les 2 ; anciennes runs à 1 starter inchangées ; 320/360/390/412 px
import os, json
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
SK, PK = 'nuzlocke-arena-v2', 'nuzlocke-arena-pantheon'
st = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
pn = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{PK}')||'{{}}')")
ids = lambda pg: [pg.locator('.cw').nth(k).get_attribute('data-c') for k in range(pg.locator('.cw').count())]
pills = lambda pg: [x.upper() for x in pg.locator('.cw .bp').all_inner_texts()]
OVER = """()=>{const B=document.getElementById('ovBody'),r=B.getBoundingClientRect(),o=[];if(r.left<-1||r.right>innerWidth+1)o.push('largeur');
 B.querySelectorAll('button,h2,.stp,.cname').forEach(e=>{const q=e.getBoundingClientRect();if(q.width&&(q.left<-1||q.right>innerWidth+1))o.push(e.id||e.className||e.tagName)});return o}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((320, 568), (360, 740), (390, 844), (412, 915)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
        pg.goto(URL); pg.wait_for_timeout(500)
        chk('Choisis 2 starters, chacun parmi 3 champions tirés au hasard.' in pg.inner_text('#home'), f'{W} règle sur l\'accueil')
        # annulation au 1er écran
        pg.click('#start'); pg.wait_for_selector('#pkOk'); pg.mouse.click(5, 5); pg.wait_for_timeout(200)
        chk(not st(pg) and pg.is_hidden('#ov'), f'{W} 1er écran fermé : pas de run')
        # annulation au 2e écran
        nx = pn(pg).get('next', 1)
        pg.click('#start'); pg.wait_for_selector('#pkOk'); pg.click('.cw >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(450)
        chk('2e starter' in pg.inner_text('#ovBody h2'), f'{W} 2e écran ouvert')
        pg.mouse.click(5, 5); pg.wait_for_timeout(200)
        chk(not st(pg) and pg.is_hidden('#ov') and pn(pg).get('next', 1) == nx, f'{W} 2e écran fermé : pas de run, numéro inchangé')
        # parcours complet, plusieurs fois
        for i in range(8 if W == 360 else 3):
            pg.evaluate(f"localStorage.removeItem('{SK}')"); pg.reload(); pg.wait_for_timeout(300)
            nx = pn(pg).get('next', 1)
            pg.click('#start'); pg.wait_for_selector('#pkOk')
            t = pg.inner_text('#ovBody'); a = ids(pg); pa = pills(pg)
            chk('1er starter' in pg.inner_text('#ovBody h2') and '1 sur 2' in ' '.join(pg.inner_text('#ovBody .stp').split()), f'{W} 1er écran : titre et étape ({t[:60]!r})')
            chk(len(a) == 3 and len(set(a)) == 3, f'{W} 1er tirage : 3 champions différents {a}')
            chk(pg.is_disabled('#pkOk') and pg.inner_text('#pkOk').strip().lower() == 'suivant', f'{W} « Suivant » grisé avant le choix')
            chk(pg.evaluate(OVER) == [], f'{W} 1er écran : débordement {pg.evaluate(OVER)}')
            k = i % 3; pg.locator('.cw').nth(k).click(); chk(pg.is_enabled('#pkOk'), f'{W} « Suivant » actif après le choix')
            if W == 360 and i == 0: pg.screenshot(path=os.path.join(srv.SHOTS, 'starters_1.png'))
            pg.click('#pkOk'); pg.wait_for_timeout(450)
            s1 = a[k]; c = ids(pg); pc = pills(pg)
            chk('2e starter' in pg.inner_text('#ovBody h2'), f'{W} 2e écran : titre')
            chk(len(c) == 3 and len(set(c)) == 3 and not set(c) & set(a), f'{W} 2e tirage : 3 nouveaux champions, aucun de la 1re rangée {a} / {c}')
            stp = ' '.join(pg.inner_text('#ovBody .stp').split())
            chk('2 sur 2' in stp and pg.evaluate("document.querySelector('#ovBody .stp img')?.getAttribute('src')||''").find(s1) >= 0, f'{W} 2e écran : rappel du 1er starter ({stp!r})')
            chk(pg.is_disabled('#pkOk') and pg.inner_text('#pkOk').strip().lower() == 'suivant', f'{W} 2e écran : « Suivant » grisé avant le choix')
            chk(pg.evaluate(OVER) == [], f'{W} 2e écran : débordement {pg.evaluate(OVER)}')
            k2 = (i + 1) % 3; pg.locator('.cw').nth(k2).click()
            if W == 360 and i == 0: pg.screenshot(path=os.path.join(srv.SHOTS, 'starters_2.png'))
            pg.click('#pkOk'); pg.wait_for_timeout(450)
            s2 = c[k2]
            chk(not st(pg), f'{W} pas encore de run avant « Commencer l\'ascension »')
            chk(pg.inner_text('#ovBody h2').strip().lower() == 'ta cordée', f'{W} récap : titre « Ta cordée »')
            imgs = pg.evaluate("[...document.querySelectorAll('#ovBody .duo2 img')].map(i=>i.getAttribute('src'))")
            chk(len(imgs) == 2 and s1 in imgs[0] and s2 in imgs[1], f'{W} récap : les 2 starters dans l\'ordre {imgs}')
            rp = [x.upper() for x in pg.locator('#ovBody .bp').all_inner_texts()]
            chk(rp == [pa[k], pc[k2]], f'{W} récap : builds affichés {rp} vs {pa[k]},{pc[k2]}')
            chk(pg.evaluate(OVER) == [], f'{W} récap : débordement {pg.evaluate(OVER)}')
            if W == 360 and i == 0: pg.screenshot(path=os.path.join(srv.SHOTS, 'starters_cordee.png'))
            pg.mouse.click(5, 5); pg.wait_for_timeout(200)
            chk(pg.is_visible('#duoGo') and not st(pg), f'{W} récap : un toucher à côté ne ferme pas')
            pg.click('#duoGo'); pg.wait_for_timeout(400)
            r = st(pg)
            chk(pg.is_hidden('#ov') and r and r['team'] == [s1, s2] and r['active'] == s1, f'{W} run lancée avec les 2 starters {r and r["team"]}')
            chk(r['build'][s1].upper() == pa[k] and r['build'][s2].upper() == pc[k2], f'{W} builds gardés {r["build"]}')
            chk(r['n'] == nx and pn(pg)['next'] == nx + 1 and r['wins'] == 0 and r['log'] == [] and r['dead'] == [], f'{W} run neuve n°{r["n"]}')
            # game 1 : au choix entre les 2, le 1er présélectionné
            pg.click('#cur'); pg.wait_for_timeout(350)
            pk = pg.locator('#ovBody .pk')
            chk(pk.count() == 2 and pk.nth(0).get_attribute('data-c') == s1 and pk.nth(0).get_attribute('aria-pressed') == 'true', f'{W} game 1 : choix entre les 2, le 1er présélectionné')
            if W == 360 and i == 0: pg.screenshot(path=os.path.join(srv.SHOTS, 'starters_game1.png'))
            if i % 2: pk.nth(1).click(); pg.wait_for_timeout(100)
            pg.click('#gW'); pg.wait_for_timeout(500)
            r = st(pg); lg = [x for x in r['log'] if x['r'] == 'V']
            chk(len(lg) == 1 and lg[0]['c'] == (s2 if i % 2 else s1) and lg[0]['h'] == 1, f'{W} game 1 jouée avec le bon starter {lg}')
            pg.reload(); pg.wait_for_timeout(500)
            chk(st(pg)['team'] == [s1, s2] and pg.is_hidden('#ov'), f'{W} rechargement : run gardée')
        # ancienne run à 1 starter : inchangée (game 1 en solo)
        old = {'n': 9, 'start': 'x', 'team': ['Ahri'], 'dead': [], 'active': 'Ahri', 'wins': 0, 'losses': 0, 'caps': 0, 'log': [], 'build': {'Ahri': 'AP'}}
        pg.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", old); pg.reload(); pg.wait_for_timeout(500)
        pg.click('#cur'); pg.wait_for_timeout(350)
        chk(pg.locator('#ovBody .pk').count() == 0 and 'Ahri' in pg.inner_text('#ovBody'), f'{W} ancienne run à 1 starter : game 1 en solo')
        pg.click('#gW'); pg.wait_for_timeout(400); chk(st(pg)['wins'] == 1, f'{W} ancienne run : victoire notée')
        chk(not errs, f'{W} erreurs JS : {errs}')
        ctx.close()
    b.close()
print(f'starters : {ok} OK, {fail} échec(s)')
