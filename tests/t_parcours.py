# Écran « Évolutions » (26/12) : bouton de l'écran Équipe, parcours (skins obtenus seulement), arbre d'une Légende, image en grand, évolution rejouée, clavier, bulles des rangs, téléphone en paysage, mouvements réduits, fichiers manquants
import json, os
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'; LJ = json.load(open(srv.ROOT + '/lignees.json'))
T5 = ['Katarina', 'Blitzcrank', 'Corki', 'Garen', 'Ahri']
def lin(c, i, **k): z = LJ[c]['l'][i]; return dict(s=list(z['s']), e=list(z['e']), n=z['n'], **k)
def mk(**k):
    W = {'Katarina': 5, 'Blitzcrank': 7, 'Corki': 7, 'Garen': 3, 'Ahri': 1}; seq = [c for c in W for _ in range(W[c])]
    log = [{'c': c, 'r': 'V', 't': 'x', 'h': i + 1, 'sk': 0} for i, c in enumerate(seq)][::-1]; n = len(seq)
    l = {'Katarina': lin('Katarina', 1), 'Blitzcrank': lin('Blitzcrank', 0), 'Corki': lin('Corki', 2), 'Garen': lin('Garen', 0)}
    r = dict(f2=1, ev2=1, n=1, start='x', team=T5, active='Ahri', dead=[], wins=n, losses=0, caps=n // 3, camps=[10, 20], reserve=[], rerolls=0, top1=0, log=log, build={c: 'AP' for c in T5}, lin=l,
             skin={'Katarina': l['Katarina']['s'][1], 'Blitzcrank': l['Blitzcrank']['s'][2], 'Corki': l['Corki']['s'][2], 'Garen': l['Garen']['s'][0]}, ux={'Garen': {str(l['Garen']['s'][0]): ['s', 0, 'acier', 3]}}, evp={'Katarina': 5, 'Blitzcrank': 7, 'Corki': 7, 'Garen': 3})
    r.update(k); return r
GEO = """()=>{const W=innerWidth,H=innerHeight,q=s=>[...document.querySelectorAll(s)],R=e=>e.getBoundingClientRect(),o=q('.pv .ct,.pv .rg,.pv .he,.pv .gm,.pv .hx7,.pv .fx,.pv .ra,.pv h2>span,.pv .sl').filter(e=>{const r=R(e);return r.left<-1||r.top<-1||r.right>W+1||r.bottom>H+1}).map(e=>e.className+e.textContent.slice(0,20));
 const hit=(a,b)=>{a=R(a);b=R(b);return a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1},c=q('.pv .ct'),ov=[];c.forEach((a,i)=>c.slice(i+1).forEach(b=>hit(a,b)&&!a.classList.contains('on')&&!b.classList.contains('on')&&ov.push('cartes')));
 q('.pv .he').forEach((a,i,l)=>{l[i+1]&&hit(a.firstChild?a:a,l[i+1])&&ov.push('noms');a.scrollWidth>a.clientWidth+1&&ov.push('nom coupé '+a.textContent)});const x=q('.pv .fx')[0];q('.pv h2>span,.pv .ct,.pv .hx7').forEach(e=>hit(x,e)&&ov.push('croix/'+e.className));
 q('.pv .no').forEach(n=>{const r=R(n),p=R(n.parentNode);(r.left<p.left||r.right>p.right||n.scrollWidth>n.clientWidth+1)&&ov.push('nom de carte '+n.textContent)});return {o,ov,sw:document.documentElement.scrollWidth>W}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    def new(W, H, ph=False, fast=True, **k):
        ctx = b.new_context(viewport={'width': W, 'height': H}, service_workers='block', **({'has_touch': True, 'is_mobile': True} if ph else {}), **k); srv.routes(ctx, evo=True, ph=ph)
        ctx.add_init_script("localStorage.getItem('nuzlocke-arena-opts')||localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}');window.__nzSnd=[]" + (';window.__nzEvoFast=14' if fast else ''))
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); return ctx, pg, er
    class Jeu:  # téléphone : le jeu est dans un cadre
        def __init__(s, pg): s.pg = pg; pg.wait_for_selector('#jeu', state='attached'); s.f = pg.query_selector('#jeu').content_frame(); s.f.wait_for_load_state()
        def __getattr__(s, k): return getattr(s.pg if k in ('screenshot', 'wait_for_timeout') else s.f, k)
    def put(pg, r, ph=False):
        pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(1300 if ph else 500); return Jeu(pg) if ph else pg
    def team(pg, c):
        if not pg.locator('.pns').count(): pg.click('.fb[data-p=team]')
        pg.wait_for_selector('.pns'); 
        if pg.locator(f'.pnw.on[data-c={c}]').count() == 0: pg.click(f'.pnw[data-c={c}]')
    def ouvre(pg, c): team(pg, c); pg.click('#pnE'); pg.wait_for_selector('.pv')
    def fige(pg): pg.evaluate("document.querySelector('.pv').classList.add('calme')"); pg.wait_for_timeout(120)
    back = lambda pg: (pg.click('#pvX'), pg.wait_for_selector('.pns'))
    kcls = lambda pg: pg.evaluate("document.getElementById('ovBody').classList[0]")
    save = lambda pg: pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')")
    # 1. tailles d'écran, tous les cas
    for W, H, ph in [(1280, 720, 0), (1440, 900, 0), (1920, 1080, 0), (873, 393, 1)]:
        ctx, pg, er = new(W, H, bool(ph)); pg = put(pg, mk(nick={'Garen': 'WWWWWWWWWWWWWWWW', 'Corki': 'MMMMMMMMMMMMMMMM'}), ph); av = save(pg)
        chk('Nuzlocke Arena' not in pg.evaluate("document.body.innerText"), f'{W} titre retiré de l’écran principal')
        for c, nb in (('Katarina', 3), ('Garen', 2), ('Ahri', 1), ('Blitzcrank', 14), ('Corki', 10)):
            ouvre(pg, c); fige(pg); g = pg.evaluate(GEO); chk(not g['o'] and not g['ov'] and not g['sw'], f'{W}x{H} {c} {g}')
            chk(pg.locator('.pv .ct').count() == nb, f"{W} {c} : {pg.locator('.pv .ct').count()} cartes au lieu de {nb}"); pg.screenshot(path=f'{srv.SHOTS}/parcours-{W}-{c}.png'); back(pg)
        chk(json.loads(av)['run']['lin'] == json.loads(save(pg))['run']['lin'] and json.loads(av)['run']['skin'] == json.loads(save(pg))['run']['skin'], f'{W} rien ne change dans la partie'); chk(not er, f'{W} erreurs {er[:2]}'); ctx.close()
    # 2. contenu
    ctx, pg, er = new(1920, 1080); put(pg, mk()); ouvre(pg, 'Katarina'); fige(pg)
    chk([x.split('\n')[0] for x in pg.locator('.pv .rg').all_inner_texts()] == ['Néophyte', 'Optio', 'Centurion'], 'rangs'); chk(pg.inner_text('.pv .ct >> nth=0') == 'Classique' and pg.inner_text('.pv .sl') == 'Lignée du sang', 'Classique, nom de la lignée')
    chk('inconnu' not in pg.inner_html('.pv') and '7' not in pg.inner_text('.pv'), 'rien n’annonce une suite'); chk(pg.locator('.pv .gm').count() == 2 and pg.locator('.pv .hit').count() == 2, 'deux fils cliquables'); back(pg)
    ouvre(pg, 'Ahri'); chk(pg.locator('.pv .gm').count() == 0 and pg.locator('.pv .sl').count() == 0, 'Ahri : une carte, sans lignée'); back(pg)
    ouvre(pg, 'Garen'); chk('Évolution instable' in pg.inner_text('.pv'), 'Garen : instable notée'); pg.wait_for_timeout(2500); chk('blob:' in pg.locator('.pv .ct >> nth=1').locator('i').first.get_attribute('style'), 'image abîmée'); back(pg)
    ouvre(pg, 'Blitzcrank'); fige(pg); chk(pg.locator('.pv .ct.mi').count() == 3 and pg.locator('.pv .he.mi').inner_text() == 'des lames' and 'Lancier Parangon' in pg.inner_text('#pvN'), 'Blitzcrank : son chemin en or')
    pg.hover('.ct[data-j="8"]'); chk('Lignée de l' in pg.inner_text('#pvN') and pg.locator('.ct.on').get_attribute('data-j') == '8', 'survol : grand à gauche'); back(pg)
    ouvre(pg, 'Corki'); chk(pg.locator('.pv .ct.mi').count() == 3, 'Corki : départ commun sur son chemin'); back(pg)
    # 3. image en grand : souris, Échap, mêmes places
    ouvre(pg, 'Katarina'); fige(pg); q0 = pg.locator('[data-v="1"]').bounding_box(); pg.click('[data-v="1"]'); pg.wait_for_selector('#pvZ'); pg.wait_for_function("getComputedStyle(document.querySelector('#pvZ .im')).opacity==='1'", timeout=5000)
    z = pg.locator('#pvZ .im').bounding_box(); chk(abs(z['width'] - 1920) < 3 and z['height'] >= 1079, f'plein écran {z}'); chk('de la Chasse' in pg.inner_text('#pvZ') and pg.evaluate("getComputedStyle(document.querySelector('#pvZ .im')).opacity") == '1', 'nom et image')
    pg.click('#pvZ'); pg.click('#pvZ', force=True, timeout=300) if pg.locator('#pvZ').count() else None; pg.mouse.move(960, 1060); pg.wait_for_timeout(800); chk(pg.locator('#pvZ').count() == 0 and pg.locator('[data-v="1"]').bounding_box() == q0 and pg.evaluate("getComputedStyle(document.querySelector('[data-v=\"1\"]>span')).visibility") == 'visible', 'refermée, la carte est revenue')
    pg.click('[data-v="2"]'); pg.wait_for_timeout(450); pg.keyboard.press('Escape'); pg.wait_for_timeout(400); chk(pg.locator('#pvZ').count() == 0 and pg.locator('.pv').count() == 1, 'Échap referme seulement l’image')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(450); chk(pg.locator('#pvZ').count() == 1, 'Entrée rouvre la carte'); pg.keyboard.press('Escape'); pg.wait_for_timeout(400); pg.keyboard.press('Escape'); pg.wait_for_selector('.pns'); chk(pg.locator('.pnw.on').get_attribute('data-c') == 'Katarina', 'Échap : retour à l’Équipe, même champion')
    # 4. évolutions rejouées
    J = lambda: pg.evaluate("window.__nzSnd.map(x=>x[0]).filter(x=>x.startsWith('evo:'))")
    ouvre(pg, 'Katarina'); fige(pg); a = save(pg); pg.click('.gm[data-g="1"]'); pg.wait_for_selector('.efin', timeout=20000); chk(J()[-1] == 'evo:ombre:nor', f'rejouée {J()}'); chk(pg.locator('#evGo').count() == 0 and pg.locator('#pvQ').count() == 1 and 'de la Chasse' in pg.inner_text('.efin'), 'croix seule, pas de bouton'); pg.click('#pvQ'); pg.wait_for_selector('.pv.calme')
    pg.locator('.hit[data-h="2"]').dispatch_event('click'); pg.wait_for_selector('#pvQ'); pg.keyboard.press('Escape'); pg.wait_for_selector('.pv.calme'); pg.wait_for_timeout(1500); chk(pg.locator('.pv').count() == 1 and pg.locator('.efin').count() == 0, 'le fil se clique ; sortie avant la fin'); chk(save(pg) == a, 'rejouer ne change rien'); back(pg)
    ouvre(pg, 'Garen'); fige(pg); pg.click('.gm'); pg.wait_for_selector('.efin', timeout=20000); chk(J()[-1] == 'evo:acier:ins:s' and 'Évolution instable' in pg.inner_text('.efin'), f'instable rejouée {J()[-1]}'); pg.keyboard.press('Tab'); pg.wait_for_selector('.pv'); pg.keyboard.press('Tab'); pg.wait_for_selector('.pns')
    ouvre(pg, 'Blitzcrank'); fige(pg); n = pg.locator('.gm').count(); chk(n == 13, f'13 fils ({n})')
    pg.click('.gm.mi >> nth=2'); pg.wait_for_selector('.efin', timeout=20000); chk(J()[-1] == 'evo:lumiere:leg' and 'Lancier Parangon' in pg.inner_text('.efin'), f'Légende {J()[-1]}'); g = pg.locator('#pvQ').bounding_box(); chk(g['x'] > 1700 and g['y'] > 90, 'croix dans le cadre'); pg.click('#pvQ'); pg.wait_for_selector('.pv')
    pg.click('.gm.au >> nth=1'); pg.wait_for_selector('.efin', timeout=20000); pg.click('#pvQ'); pg.wait_for_selector('.pv'); chk('Lancier' not in pg.inner_text('#pvN'), 'retour sur le skin regardé'); back(pg)
    # 5. bulles : l'évolution à 5 et 7 reste une surprise
    team(pg, 'Garen')
    for i, t in ((2, 'Évolution'), (3, 'Build à volonté'), (4, 'Cadre légendaire')): pg.click(f'.pnk[data-r="{i}"]'); chk(pg.inner_text('.pnp p') == t, f"bulle {i} {pg.inner_text('.pnp p')}")
    team(pg, 'Blitzcrank'); pg.click('.pnk[data-r="4"]'); chk('Évolution rare' in pg.inner_text('.pnp p'), 'Légende atteinte : évolution notée'); chk(not er, f'erreurs {er[:2]}')
    # 6. cas particuliers : Légende sans lignée, lignée changée depuis dans l'atelier, départ commun pas encore départagé, shiny avec skin choisi
    r = mk(); del r['lin']['Blitzcrank']; r['skin']['Blitzcrank'] = 0; r['lin']['Corki'] = {'s': [5, 1, 4], 'e': ['farce', 'feu', 'feu'], 'n': 'Ancienne lignée'}; r['lin']['Garen'] = dict(r['lin']['Garen'], d=[lin('Garen', 0), lin('Garen', 2)]); r['shiny'] = {'Ahri': 1}; r['skin']['Ahri'] = 14
    for z in r['log']:
        if z['c'] == 'Ahri': z['sk'] = 14
    put(pg, r); ouvre(pg, 'Blitzcrank'); chk(pg.locator('.pv .ct').count() == 1, 'Légende sans lignée : parcours simple'); back(pg)
    ouvre(pg, 'Corki'); chk(pg.locator('.he.mi').inner_text() == 'Ancienne lignée' and pg.locator('.he').count() == 4 and pg.locator('.ct.mi').count() == 3, 'ancienne lignée gardée'); back(pg)
    ouvre(pg, 'Garen'); chk(pg.locator('.pv .sl').count() == 0, 'lignée pas encore choisie : pas de nom'); back(pg); ouvre(pg, 'Ahri'); chk(pg.inner_text('.pv .no') != 'Classique', 'shiny : skin de départ choisi'); back(pg); chk(not er, f'erreurs {er[:2]}'); ctx.close()
    # 7. ouverture animée : un clic la termine
    ctx, pg, er = new(1440, 900); put(pg, mk()); ouvre(pg, 'Blitzcrank'); chk(float(pg.evaluate("getComputedStyle(document.querySelector('.ct.au')).opacity")) < .1, 'les autres lignées arrivent après'); pg.mouse.click(700, 880); pg.wait_for_timeout(150); chk(pg.evaluate("getComputedStyle(document.querySelector('.ct.au')).opacity") == '1', 'un clic termine l’ouverture'); ctx.close()
    # 8. téléphone : 1er appui à gauche, 2e en grand
    ctx, pg, er = new(873, 393, True); pg = put(pg, mk(), 1); team(pg, 'Blitzcrank'); pg.tap('#pnE'); pg.wait_for_selector('.pv'); fige(pg); pg.tap('.ct[data-j="8"]'); pg.wait_for_timeout(200); chk(pg.locator('#pvZ').count() == 0 and 'oxydation' in pg.inner_text('#pvN'), '1er appui'); pg.tap('.ct[data-j="8"]'); pg.wait_for_timeout(600); chk(pg.locator('#pvZ').count() == 1, '2e appui'); pg.tap('#pvZ'); pg.wait_for_timeout(450); pg.tap('.gm.mi >> nth=0'); pg.wait_for_selector('.efin', timeout=20000); pg.tap('#pvQ'); pg.wait_for_selector('.pv'); pg.tap('#pvX'); pg.wait_for_selector('.pns'); chk(not er, f'téléphone {er[:2]}'); ctx.close()
    # 9. mouvements réduits, lignées absentes
    ctx, pg, er = new(1440, 900, reduced_motion='reduce'); put(pg, mk()); ouvre(pg, 'Katarina'); pg.click('[data-v="1"]'); pg.wait_for_timeout(150); chk(pg.locator('#pvZ').count() == 1, 'réduit : image'); pg.click('#pvZ'); pg.wait_for_timeout(150); chk(pg.locator('#pvZ').count() == 0, 'réduit : fermée'); pg.click('.gm >> nth=0'); pg.wait_for_selector('.efin'); pg.click('#pvQ'); pg.wait_for_selector('.pv'); chk(not er, f'réduit {er[:2]}'); ctx.close()
    ctx, pg, er = new(1440, 900); ctx.route('**/lignees.json', lambda q: q.abort()); put(pg, mk()); ouvre(pg, 'Blitzcrank'); chk(pg.locator('.ct.mi').count() == 3, 'sans lignees.json : son chemin seul'); back(pg); ouvre(pg, 'Katarina'); chk(pg.locator('.pv .ct').count() == 3 and not er, f'sans lignees.json {er[:2]}'); ctx.close(); b.close()
print(f'{ok} OK, {fail} échec(s)')
