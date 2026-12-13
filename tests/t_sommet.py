# Sommet : drapeau agrandi planté sur la pointe (sans étiquette « Sommet · 50 ») sur la montagne, l'aperçu et le souvenir sépia du Panthéon ;
# pointe nette (plus de replat) ; fiche d'une game sans la phrase « … arrivera avec l'API »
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
SK, PK = 'nuzlocke-arena-v2', 'nuzlocke-arena-pantheon'
T5 = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, n=None):
    log = []
    for i in range(1, g + 1):
        log.append({'c': T5[i % 5], 'r': 'V' if i % 4 else 'D', 't': '07/12 21:%02d' % (i % 60), 'h': i, **({'top': 1} if i % 7 == 0 else {})})
        if i % 3 == 0: log.append({'c': 'Nami', 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    r = {'start': '07/12 20:00', 'team': list(T5), 'dead': [], 'active': 'Ahri', 'wins': g, 'losses': 0, 'caps': g // 3,
         'camps': [x for x in (10, 20, 30, 40) if x <= g], 'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': {}}
    if n: r['n'] = n
    return r
# mesures dans une montagne donnée (#mtnIn, #pvIn ou #souvIn)
M = """(id)=>{const box=document.getElementById(id),s=box.querySelector('svg.scn'),sr=s.getBoundingClientRect();
 const sn=[...s.querySelectorAll('path')].find(e=>e.getAttribute('fill')=='url(#mSnow)'),m=sn.getAttribute('d').match(/^M([\\d.]+),([\\d.]+)/);
 const body=s.querySelector('polygon').getAttribute('points').split(' ').map(p=>p.split(',').map(Number));
 const fl=box.querySelectorAll('svg.pkf'),f=fl[0];if(!f)return {nfl:0,peak:box.querySelectorAll('.peak').length,txt:box.textContent};const fr=f.getBoundingClientRect();
 return {nfl:fl.length,peak:box.querySelectorAll('.peak').length,txt:box.textContent,fw:fr.width,fh:fr.height,pole:fr.left+fr.width*2/28,poleB:fr.bottom,
  apex:[sr.left+ +m[1],sr.top+ +m[2]],tip:body[0],second:body[1],last:body[body.length-1],halo:box.querySelectorAll('.pkh').length}}"""
def flag_ok(o, tag):
    chk(o['nfl'] == 1, f'{tag} : un seul drapeau ({o["nfl"]})')
    if not o['nfl']: return
    chk(o['peak'] == 0 and 'Sommet · 50' not in o['txt'], f'{tag} : plus d\'étiquette « Sommet · 50 »')
    chk(abs(o['fw'] - 34) < 0.6 and abs(o['fh'] - 41) < 0.6, f'{tag} : drapeau 34×41 ({o["fw"]:.1f}×{o["fh"]:.1f})')
    chk(abs(o['pole'] - o['apex'][0]) < 0.8, f'{tag} : mât sur la pointe ({o["pole"]:.1f} / {o["apex"][0]:.1f})')
    chk(3 <= o['poleB'] - o['apex'][1] <= 8, f'{tag} : mât planté dans la neige ({o["poleB"] - o["apex"][1]:.1f} px)')
    chk(o['halo'] == 1, f'{tag} : halo doré')
    # pointe nette : le premier point à gauche et à droite est la pointe elle-même (plus de replat)
    chk(abs(o['tip'][0] - o['second'][0]) < 0.11 and abs(o['tip'][0] - o['last'][0]) < 0.11, f'{tag} : pointe sans replat {o["tip"]} {o["second"]} {o["last"]}')
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((320, 568), (360, 740), (390, 844), (412, 915)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        ctx.add_init_script("window.__nzRp=60")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
        pg.goto(URL); pg.wait_for_timeout(300)
        PAN = {'next': 6, 'runs': [{'n': 4, 'st': 'sum', 'end': '09/12 23:10', 'r': mk(50, n=4)}, {'n': 3, 'st': 'fall', 'end': '08/12 22:00', 'r': mk(17, n=3)}]}
        pg.evaluate("([a,b,k,p])=>{localStorage.setItem(k,JSON.stringify({run:a}));localStorage.setItem(p,JSON.stringify(b))}", [mk(30, n=5), PAN, SK, PK])
        pg.reload(); pg.wait_for_timeout(600); pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        pg.evaluate("document.getElementById('mtn').scrollTop=0"); pg.wait_for_timeout(150)
        flag_ok(pg.evaluate(M, 'mtnIn'), f'{W} montagne')
        # fiche d'une game : plus de phrase sur l'API
        pg.evaluate("document.querySelector('#mtnIn .nd[data-g=\"3\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(150)
        pg.click('#mtnIn .nd[data-g="3"]'); pg.wait_for_timeout(300)
        t = pg.inner_text('#ovBody')
        chk('Game 3' in t and 'Jouée le 07/12 21:03.' in t and 'Capture : Nami.' in t, f'{W} fiche de game : date et capture ({t!r})')
        chk('API' not in t and 'arrivera' not in t and 'historique détaillé' not in t.lower(), f'{W} fiche de game : plus de phrase sur l\'API')
        chk(t.rstrip().endswith('Fermer') or 'Fermer' in t, f'{W} fiche de game : bouton Fermer')
        pg.locator('#ovBody button', has_text='Fermer').first.click(); pg.wait_for_timeout(200)
        pg.evaluate("document.querySelector('#mtnIn .nd[data-g=\"4\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(150); pg.click('#mtnIn .nd[data-g="4"]'); pg.wait_for_timeout(300)
        t = pg.inner_text('#ovBody'); chk('Jouée le 07/12 21:04.' in t and 'Capture' not in t and 'API' not in t, f'{W} fiche de game sans capture : {t!r}')
        pg.locator('#ovBody button', has_text='Fermer').first.click(); pg.wait_for_timeout(200)
        # Panthéon : aperçu et souvenir sépia
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(250); pg.click('[data-t=pan]'); pg.wait_for_timeout(300)
        for n in ('4', '3'):
            pg.click(f'.prow[data-n="{n}"]'); pg.wait_for_timeout(700)
            flag_ok(pg.evaluate(M, 'pvIn'), f'{W} aperçu run {n}')
            pg.click('#pvw'); pg.wait_for_timeout(800)
            chk(pg.is_visible('#souvW') and pg.is_hidden('#ov'), f'{W} souvenir run {n} ouvert')
            pg.evaluate("document.getElementById('souv').scrollTop=0"); pg.wait_for_timeout(150)
            flag_ok(pg.evaluate(M, 'souvIn'), f'{W} souvenir run {n}')
            chk('sepia' in pg.evaluate("getComputedStyle(document.getElementById('souvIn')).filter"), f'{W} souvenir run {n} : ton sépia')
            if W == 360 and n == '4': pg.screenshot(path=os.path.join(srv.SHOTS, 'sommet_souvenir.png'))
            # fiche de game depuis le souvenir
            pg.evaluate("document.querySelector('#souvIn .nd[data-g=\"6\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(150)
            pg.click('#souvIn .nd[data-g="6"]'); pg.wait_for_timeout(300)
            t = pg.inner_text('#ovBody'); chk('Game 6' in t and 'API' not in t, f'{W} souvenir run {n} : fiche de game sans phrase API')
            pg.locator('#ovBody button', has_text='Fermer').first.click(); pg.wait_for_timeout(200)
            pg.click('#souvBack'); pg.wait_for_timeout(400); pg.click('#rfBack'); pg.wait_for_timeout(300)
        chk(not errs, f'{W} erreurs JS : {errs}')
        ctx.close()
    b.close()
print(f'sommet : {ok} OK, {fail} échec(s)')
