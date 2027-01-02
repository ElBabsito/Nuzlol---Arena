# Round de capture (toutes les 3 games) : capture seulement si on le gagne (victoire ou 1re place) ; perdu = pas de recrue
# (texte dans la confirmation de défaite et dans la fiche de la game), décompte juste ensuite (game 6, 9…), rechargement, fin de run
import os
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
SK = 'nuzlocke-arena-v2'
st = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
T = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, team=('Ahri', 'Garen'), caps=None):
    log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)], 'r': 'V', 't': '16/12 18:%02d' % i, 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T[2 + (i // 3) % 3], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    return {'n': 7, 'start': '16/12 18:00', 'team': list(team), 'dead': [], 'active': team[0], 'wins': g, 'losses': 0,
            'caps': g // 3 if caps is None else caps, 'log': log, 'build': {c: 'AP' for c in team}, 'rerolls': 0, 'top1': 0}
def put(pg, r):
    pg.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", r); pg.reload(); pg.wait_for_timeout(500)
def play(pg, res, who=None):
    pg.click('#cur'); pg.wait_for_timeout(300)
    if who: pg.click(f'#ovBody .pk[data-c="{who}"]'); pg.wait_for_timeout(80)
    pg.click({'top': '#gT', 'V': '#gW', 'D': '#gL'}[res]); pg.wait_for_timeout(350)
    t = ''
    if res == 'D':
        t = pg.inner_text('#ovBody'); pg.click('#ovBody button.defeat'); pg.wait_for_timeout(600)
    else: pg.wait_for_timeout(300)
    if res == 'top' and pg.locator('#bOk').count(): pg.click('#bOk'); pg.wait_for_timeout(500)
    return t
capOpen = lambda pg: pg.locator('#cpOk').count() > 0 and pg.is_visible('#ov')
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((360, 740), (320, 568)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
        pg.goto(URL); pg.wait_for_timeout(400)
        pg.evaluate(f"localStorage.removeItem('{SK}')"); pg.reload(); pg.wait_for_timeout(400)
        home = pg.inner_text('#home').replace('\xa0', ' ')
        chk('round de capture : gagne-le pour choisir une recrue parmi 3 champions. Perdu, pas de recrue.' in home and 'gagnées ou perdues' not in home, f'{W} règle de l\'accueil')
        # 1) défaite au round de capture (game 3) : pas de recrue
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['log'] = [x for x in r['log'] if x['r'] != 'C']; put(pg, r)
        t = play(pg, 'D', 'Ahri')
        chk('Round de capture perdu : pas de recrue.' in t.replace('\xa0', ' '), f'{W} confirmation de défaite au round de capture : {t!r}')
        r = st(pg)
        chk(not capOpen(pg) and r['caps'] == 0 and r.get('capMiss') == 1 and not r.get('offer'), f'{W} game 3 perdue : pas de capture (caps={r["caps"]}, capMiss={r.get("capMiss")}, ov={pg.is_visible("#ov")})')
        chk(not [x for x in r['log'] if x['r'] == 'C'], f'{W} game 3 perdue : rien dans le journal')
        if W == 360: pg.screenshot(path=os.path.join(srv.SHOTS, 'capvictoire_apres_defaite.png'))
        pg.reload(); pg.wait_for_timeout(700)
        chk(not capOpen(pg) and st(pg)['caps'] == 0, f'{W} rechargement : la capture ne revient pas')
        pg.evaluate("document.querySelector('#mtnIn .nd[data-g=\"3\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(150)
        pg.click('#mtnIn .nd[data-g="3"]'); pg.wait_for_timeout(300); t = pg.inner_text('#ovBody')
        chk('Round de capture perdu : pas de recrue.' in t.replace('\xa0', ' '), f'{W} fiche de la game 3 : {t!r}')
        if W == 360: pg.screenshot(path=os.path.join(srv.SHOTS, 'capvictoire_fiche.png'))
        pg.locator('#ovBody button', has_text='Fermer').first.click(); pg.wait_for_timeout(200)
        # défaite hors round de capture : pas de mention, capMiss inchangé
        t = play(pg, 'D', 'Garen')
        chk('capture' not in t.lower() and st(pg).get('capMiss') == 1 and not capOpen(pg), f'{W} défaite à la game 4 : pas de mention ({t!r})')
        play(pg, 'V')
        # game 6 gagnée : capture
        play(pg, 'V'); pg.wait_for_timeout(300)
        chk(capOpen(pg), f'{W} game 6 gagnée : capture proposée')
        pg.click('.cw >> nth=0'); pg.click('#cpOk'); pg.wait_for_timeout(600)
        r = st(pg); chk(r['caps'] == 1 and r.get('capMiss') == 1 and len([x for x in r['log'] if x['r'] == 'C']) == 1, f'{W} game 6 : 1 capture (caps={r["caps"]})')
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        # game 7, 8 gagnées puis 9 en 1re place : bonus puis capture
        play(pg, 'V'); play(pg, 'V')
        chk(not capOpen(pg), f'{W} games 7-8 : pas de capture')
        play(pg, 'top'); pg.wait_for_timeout(400)
        chk(capOpen(pg), f'{W} game 9 en 1re place : capture proposée')
        pg.click('.cw >> nth=1'); pg.click('#cpOk'); pg.wait_for_timeout(600)
        r = st(pg); chk(r['caps'] == 2 and r.get('capMiss') == 1, f'{W} game 9 : 2 captures en tout')
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        # game 10-11 puis 12 perdue : pas de capture, capMiss=2
        while (st(pg)['wins'] + st(pg)['losses']) < 11:
            pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
            if pg.locator('#cur').count() == 0: break
            play(pg, 'V'); pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        r = st(pg)
        if pg.locator('#cur').count():
            t = play(pg, 'D')
            r = st(pg)
            chk('Round de capture perdu' in t and not capOpen(pg) and r['caps'] == 2 and r.get('capMiss') == 2, f'{W} game 12 perdue : pas de capture (caps={r["caps"]}, capMiss={r.get("capMiss")})')
        # 2) dernier champion perdu au round de capture : fin de run, pas de capture
        r = mk(2, team=('Ahri',), caps=0); r['log'] = [x for x in r['log'] if x['r'] != 'C']; put(pg, r)
        play(pg, 'D')
        chk('Run terminé' in pg.inner_text('#ovBody') and pg.locator('#cpOk').count() == 0, f'{W} dernier champion perdu à la game 3 : fin de run sans capture')
        # 3) victoire au round de capture : capture, comme avant
        r = mk(2, caps=0); r['log'] = [x for x in r['log'] if x['r'] != 'C']; put(pg, r)
        play(pg, 'V'); pg.wait_for_timeout(300)
        chk(capOpen(pg) and not st(pg).get('capMiss'), f'{W} game 3 gagnée : capture proposée')
        pg.reload(); pg.wait_for_timeout(800)
        chk(capOpen(pg), f'{W} game 3 gagnée puis rechargement : la capture revient')
        # 4) ancienne sauvegarde : capture déjà faite après une défaite à la game 3, rien ne change
        r = mk(5, caps=1); r['log'][-4]['r'] = 'D'; r['wins'] = 4; r['losses'] = 1; put(pg, r)
        r2 = st(pg); chk(r2['caps'] == 1 and not r2.get('capMiss') and not capOpen(pg), f'{W} ancienne run (capture après défaite) : inchangée')
        chk(not errs, f'{W} erreurs JS : {errs}')
        ctx.close()
    b.close()
print(f'capture à la victoire : {ok} OK, {fail} échec(s)')
raise SystemExit(fail > 0)
