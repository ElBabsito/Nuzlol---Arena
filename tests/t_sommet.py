# Sommet : drapeau agrandi planté sur la pointe (sans étiquette « Sommet · 50 ») sur la montagne, l'aperçu et le souvenir sépia du Panthéon ;
# pointe de l'illustration ; fiche d'une game sans la phrase « … arrivera avec l'API »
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
M = """(id)=>{const box=document.getElementById(id),im=box.querySelector('img.mimg'),ir=im.getBoundingClientRect(),k=ir.width/MIMG.w;
 const pied=[ir.left+MIMG.G[50][0]*k,ir.top+MIMG.G[50][1]*k];
 const fl=box.querySelectorAll('.pkd'),f=fl[0];if(!f)return {nfl:0,peak:box.querySelectorAll('.peak').length,txt:box.textContent};const fr=f.getBoundingClientRect(),cs=getComputedStyle(f);
 return {nfl:fl.length,peak:box.querySelectorAll('.peak').length,txt:box.textContent,fw:fr.width/k,fh:fr.height/k,mx:fr.left+fr.width*38/160,my:fr.top+fr.height*194/216,
  pied,inImg:fr.left>=ir.left&&fr.right<=ir.right&&fr.top>=ir.top,lan:f.querySelectorAll('i').length,old:box.querySelectorAll('.pkf,.pkh').length,bg:cs.backgroundImage.includes('img/drapeau-v1.webp'),an:cs.animationName}}"""
def flag_ok(o, tag):
    chk(o['nfl'] == 1, f'{tag} : un seul drapeau ({o["nfl"]})')
    if not o['nfl']: return
    chk(o['peak'] == 0 and 'Sommet · 50' not in o['txt'], f'{tag} : plus d\'étiquette « Sommet · 50 »')
    chk(abs(o['fw'] - 25.5) < 0.3 and abs(o['fh'] - 34.4) < 0.3, f'{tag} : drapeau à l\'échelle de la montagne ({o["fw"]:.1f}×{o["fh"]:.1f})')
    chk(abs(o['mx'] - o['pied'][0]) < 1.5 and abs(o['my'] - o['pied'][1]) < 1.5, f'{tag} : mât planté au bout du sentier ({o["mx"]:.1f},{o["my"]:.1f} / {o["pied"]})')
    chk(o['lan'] == 1 and o['old'] == 0 and o['bg'] and o['an'] == 'pkd', f'{tag} : drapeau peint animé, lanterne, plus d\'ancien drapeau ({o})')
    # pointe de l'illustration : le drapeau reste dans l'image (ciel au-dessus du sommet)
    chk(o['inImg'], f'{tag} : drapeau dans l\'illustration')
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
        chk('Game 3' in t and 'Jouée le 07/12 21:03.' in t and 'Capture : Nami.' in t.replace('\xa0', ' '), f'{W} fiche de game : date et capture ({t!r})')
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
