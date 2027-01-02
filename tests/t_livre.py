# Livre des lignées (26/12) : progression tirée de la run et du Panthéon, gardée pour toujours, instables, pages, recherche, lettres, arbre, image en grand, évolution rejouée, croix et Échap, Journal et accueil, export / import / retour, téléphone, mouvements réduits, hors connexion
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
def lin(c, i): z = LJ[c]['l'][i]; return dict(s=list(z['s']), e=list(z['e']), n=z['n'])
def mk(W, start='x', **k):
    seq = [c for c in W for _ in range(W[c])]; log = [{'c': c, 'r': 'V', 't': 'x', 'h': i + 1, 'sk': 0} for i, c in enumerate(seq)][::-1]; n = len(seq)
    r = dict(f2=1, ev2=1, n=1, start=start, team=T5, active='Ahri', dead=[], wins=n, losses=0, caps=n // 3, camps=[10, 20], reserve=[], rerolls=0, top1=0, log=log, build={c: 'AP' for c in T5}, lin={}, skin={}, ux={}, evp={}); r.update(k); return r
bl, ka, ga = lin('Blitzcrank', 2), lin('Katarina', 0), lin('Garen', 0)
R1 = mk({'Katarina': 5, 'Blitzcrank': 7, 'Garen': 3, 'Ahri': 1}, lin={'Blitzcrank': bl, 'Katarina': ka, 'Garen': ga}, evp={'Blitzcrank': 7, 'Katarina': 5, 'Garen': 3}, ux={'Garen': {str(ga['s'][0]): ['s', 0, 'acier', 3]}}, skin={'Blitzcrank': bl['s'][2], 'Katarina': ka['s'][1], 'Garen': ga['s'][0]})
R1['log'][0]['top'] = 1
az = LJ['Azir']['l'][0]['s']; R2 = mk({'Azir': 4, 'Zed': 1}, start='01/12 10:00', n=4)
R2['log'][[l['c'] for l in R2['log']].index('Azir')]['evo'] = [3, 0, az[0]]
R2['log'].insert(0, {'c': 'Zed', 'r': 'D', 't': 'x', 'h': 6}); PAN = {'next': 6, 'runs': [{'n': 4, 'st': 'fall', 'end': '02/12', 'r': R2}]}
tot = len({(c, s) for c, v in LJ.items() for z in v['l'] for s in z['s'] + ([z['b'][1]] if z.get('b') else []) if s >= 0})
ATT = lambda W: len([s for s in W if s >= 0])
GEO = """()=>{const q=s=>[...document.querySelectorAll(s)],R=e=>e.getBoundingClientRect(),A=[],P=q('.liv>.pag').map(R);q('.vg,.vg>b,.pag .ct,.pag .he,.pag .ra,.pag h2>span,.dst,.ins>span,.dx .fx,.dx .fl,.abc button,.cpt,.dx>h1>span,.ou input').forEach(e=>{const r=R(e);if(r.left<0||r.top<0||r.right>innerWidth||r.bottom>innerHeight)A.push('hors écran '+e.className+e.textContent.slice(0,12))});
 q('.liv>.pag').forEach((p,i)=>p.querySelectorAll('.vg,.ct,.he,.ra,h2>span,.ins>span').forEach(e=>{const r=R(e),m=P[i].width*.03;if(r.left<P[i].left+m||r.right>P[i].right-m||r.top<P[i].top+m||r.bottom>P[i].bottom-m)A.push('hors cadre '+e.className+' '+e.textContent.slice(0,14))}));
 q('.vg>b').forEach(e=>e.scrollWidth>e.clientWidth+1&&A.push('nom coupé '+e.textContent));q('.pag .he').forEach(e=>(e.scrollWidth>e.clientWidth+2||e.scrollHeight>e.clientHeight+4)&&A.push('lignée coupée '+e.textContent));
 const C=q('.pag .ct,.vg');C.forEach((a,i)=>C.slice(i+1).forEach(b=>{const x=R(a),y=R(b);if(x.left<y.right-1&&y.left<x.right-1&&x.top<y.bottom-1&&y.top<x.bottom-1)A.push('cartes superposées')}));const rg=document.createRange();rg.selectNodeContents(q('.cpt')[0]);const a=rg.getBoundingClientRect(),b=R(q('.ou input')[0]);if(b.right>a.left&&b.bottom>a.top)A.push('recherche sur le compteur');return A}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    class Jeu:
        def __init__(s, pg): s.pg = pg; pg.wait_for_selector('#jeu', state='attached'); s.f = pg.query_selector('#jeu').content_frame(); s.f.wait_for_load_state()
        def __getattr__(s, k): return getattr(s.pg if k in ('screenshot', 'wait_for_timeout') else s.f, k)
    def new(W, H, ph=False, run=R1, pan=PAN, **k):
        ctx = b.new_context(viewport={'width': W, 'height': H}, service_workers='block', **({'has_touch': True, 'is_mobile': True} if ph else {}), **k); srv.routes(ctx, evo=True, ph=ph)
        ctx.add_init_script("localStorage.getItem('nuzlocke-arena-opts')||localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}');window.__nzSnd=[];window.__nzEvoFast=14")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL)
        pg.evaluate("([r,p])=>{localStorage.removeItem('nuzlocke-arena-livre');r?localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r})):localStorage.removeItem('nuzlocke-arena-v2');localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify(p))}", [run, pan]); pg.reload(); pg.wait_for_timeout(1300 if ph else 600)
        return ctx, Jeu(pg) if ph else pg, er
    def W_(g, t=0):  # sans durée : attend que la page ait fini de tourner
        g.wait_for_timeout(t or 150)
        if not t: g.wait_for_function("()=>!document.querySelector('.leaf')"); g.wait_for_timeout(80)
    def ouvre(g, ph=False): g.click('.fb[data-p=journal]'); W_(g, 400); g.click('#dexJ'); g.wait_for_selector('.liv .vg'); W_(g, 500)
    LVR = "()=>JSON.parse(localStorage.getItem('nuzlocke-arena-livre')||'null')"
    # 1. progression
    ctx, g, er = new(1920, 1080); lv = g.evaluate(LVR); chk(lv and len(lv['r']) == 2, 'deux runs dans le livre'); C = [v['c'] for k, v in lv['r'].items() if k.startswith('x|')][0]
    chk(C['Blitzcrank']['g'] == [s for s in bl['s'] if s > 0] and C['Blitzcrank']['v'] == 7, f'Légende : toute sa lignée {C["Blitzcrank"]}'); chk(C['Katarina']['g'] == ka['s'][:2], 'Katarina : 2 évolutions'); chk(C['Garen']['g'] == [] and C['Garen']['i'] == [[ga['s'][0], 's', 0, 'acier']], f'Garen : instable seulement {C["Garen"]}'); chk(C['Ahri'] == {'v': 1, 't': 1, 'g': [], 'i': []}, f'Ahri : jouée, sans évolution {C["Ahri"]}')
    ouvre(g); n = len([s for s in bl['s'] if s > 0]) + 2 + 1; t = g.inner_text('.cpt').replace('\u00a0', '').replace(' ', ''); chk(t.lower() == f'{n}évolutionssur{tot}·6championssur173'.lower(), f'compteur {t}')
    chk(g.locator('.vg').count() == 40, '40 champions'); chk(g.locator('.vg:not(.no)').count() == 4 and g.inner_text('.vg[data-c=Ahri] em') == f'0 / {len({s for z in LJ["Ahri"]["l"] for s in z["s"] + ([z["b"][1]] if z.get("b") else []) if s >= 0})}', 'joués sur les 2 premières pages'); chk(g.locator('.vg[data-c=Garen] .ro').count() == 1, 'marque instable'); chk('_0.webp' in g.get_attribute('.vg[data-c=Blitzcrank] i', 'style'), 'skin de base'); chk(g.locator('#dxf').count() == 0, 'pas de filtre')
    # 2. navigation
    chk(g.is_disabled('#dxa') and not g.is_disabled('#dxb'), 'flèches au début'); g.click('#dxb'); W_(g); chk(g.locator('.leaf').count() == 0 and g.locator('.vg[data-c=Aatrox]').count() == 0 and g.locator('.vg').count() == 40, 'page suivante')
    for _ in range(4):
        if not g.is_disabled('#dxb'): g.click('#dxb'); W_(g)
    chk(g.is_disabled('#dxb') and g.locator('.vg').count() == 13 and g.locator('.vg[data-c=Zyra]').count() == 1, f'dernière page {g.locator(".vg").count()}'); g.click('[data-l=A]'); W_(g); chk(g.locator('.vg[data-c=Aatrox]').count() == 1, 'lettre A')
    g.click('#dxb'); g.click('#dxb', force=True); W_(g, 2000); chk(g.locator('.vg').count() == 40 and g.locator('.leaf').count() == 0, f'double clic rapide {g.locator(".vg").count()} {g.locator(".leaf").count()} {[x.get_attribute("data-c") for x in g.locator(".vg").all()][:3]}'); g.fill('#dxq', 'bel'); W_(g, 150); chk(g.locator('.vg').count() == 1 and g.is_disabled('#dxb'), f'recherche bel {[x.get_attribute("data-c") for x in g.locator(".vg").all()][:5]} {g.is_disabled("#dxb")}'); g.fill('#dxq', 'zzz'); chk(g.locator('.vide').count() == 1, 'recherche vide'); g.fill('#dxq', "k'sa"); W_(g, 150); chk(g.locator('.vg[data-c=KSante]').count() == 1, 'recherche accents'); g.fill('#dxq', '')
    # 3. champion
    g.click('.vg[data-c=Blitzcrank]'); g.wait_for_selector('.pag .ct.mi'); W_(g); nd = [s for z in LJ['Blitzcrank']['l'] for s in z['s'] if s >= 0]
    chk(g.inner_text('.pag h2').lower() == 'blitzcrank' and g.locator('.ct.mi').count() >= len(bl['s']) and g.locator('.dc').count() > 0, 'arbre de Blitzcrank'); chk(all(z['n'].split(' ', 1)[1].split('l’')[-1].split("l'")[-1].lower() in ' '.join(g.locator('.pag .he').all_inner_texts()).lower().replace('\n', ' ') for z in LJ['Blitzcrank']['l']), 'noms des lignées'); chk('dos-inconnu' in g.get_attribute('.dc i', 'style') and all('_' not in x for x in g.eval_on_selector_all('.dc', 'l=>l.map(e=>e.title||"")')), 'dos sans nom')
    chk(g.locator('.dst svg').count() == 2 and g.inner_text('.dst span:first-child').strip() == '7', 'victoires'); g.locator('.ct.mi').first.click(); W_(g, 700); chk(g.locator('#pvZ').count() == 1, 'image en grand'); g.keyboard.press('Escape'); W_(g, 500); chk(g.locator('#pvZ').count() == 0 and g.locator('.liv').count() == 1, 'Échap ferme l’image')
    g.locator('.gm').first.click(); g.wait_for_selector('.pvq', timeout=9000); W_(g, 1500); g.click('.pvq'); g.wait_for_selector('.pag .ct.mi', timeout=9000); W_(g, 600); chk(g.inner_text('.pag h2').lower() == 'blitzcrank', 'retour après l’évolution')
    g.click('#dxb'); W_(g); chk(g.inner_text('.pag h2').lower() == 'brand' and g.locator('.pag .ct.mi').count() == 0, 'champion suivant, jamais joué'); g.keyboard.press('Escape'); W_(g); chk(g.locator('.vg').count() == 40, 'Échap : retour aux pages')
    g.click('.vg[data-c=Garen]'); g.wait_for_selector('.ins i'); W_(g); chk('data:image' in g.get_attribute('.ins i', 'style') and g.locator('.ins>span').count() == 1, 'médaillon instable prêt'); g.click('#pvX'); W_(g); g.click('#pvX'); W_(g, 500); chk(g.locator('#jBody').count() == 1 and g.is_visible('#ov'), 'retour au Journal'); chk(not er, f'erreurs {er}')
    # 4. gardé pour toujours, nouvelles victoires sans doublon
    g.evaluate("()=>{localStorage.removeItem('nuzlocke-arena-v2');localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify({next:7,runs:[]}))}"); g.reload(); W_(g, 600); chk(len(g.evaluate(LVR)['r']) == 2, 'gardé sans run ni Panthéon'); g.click('#dexHome'); g.wait_for_selector('.liv .vg'); chk(g.locator('.vg:not(.no)').count() == 4, 'ouvert depuis l’accueil'); g.click('#pvX'); W_(g, 300); chk(g.is_hidden('#ov') and g.is_visible('#home'), 'retour à l’accueil')
    r3 = json.loads(json.dumps(R1)); r3['log'].insert(0, {'c': 'Ahri', 'r': 'V', 't': 'x', 'h': 17, 'sk': 0}); r3['wins'] += 1; g.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r3); g.reload(); W_(g, 600); lv = g.evaluate(LVR); chk(len(lv['r']) == 2 and sum(v['c'].get('Ahri', {}).get('v', 0) for v in lv['r'].values()) == 2, 'même run complétée'); ctx.close()
    # 5. export, import, retour
    ctx, g, er = new(1280, 720); g.click('.fb[data-p=opts]'); W_(g, 400); g.locator('#ovBody button', has_text='Exporter').first.click(); W_(g, 300); g.click('#svCode'); W_(g, 600); code = g.input_value('#svOut'); chk(code.startswith('NZ'), 'code'); ctx.close()
    vi = mk({'Lux': 2}, start='20/12 09:00', n=2); ctx, g, er = new(1280, 720, run=vi, pan={'next': 3, 'runs': []}); chk(len(g.evaluate(LVR)['r']) == 1, 'autre appareil'); g.click('.fb[data-p=opts]'); W_(g, 400); g.locator('#ovBody button', has_text='Importer').first.click(); W_(g, 300); g.fill('#svTa', code); g.click('#svGo'); W_(g, 500); g.click('#svYes'); W_(g, 1500); chk(len(g.evaluate(LVR)['r']) == 3, f'import : 3 runs {len(g.evaluate(LVR)["r"])}')
    g.click('.fb[data-p=opts]'); W_(g, 400); g.locator('#ovBody button', has_text='avant l').first.click(); W_(g, 300); g.locator('#ovBody button', has_text='Revenir').last.click(); W_(g, 1500); chk(len(g.evaluate(LVR)['r']) == 1, 'retour à avant l’import'); chk(not er, f'erreurs {er}'); ctx.close()
    # 6. données abîmées, fichiers manquants
    ctx, g, er = new(1280, 720); g.evaluate("localStorage.setItem('nuzlocke-arena-livre','{oups')"); g.reload(); W_(g, 600); chk(len(g.evaluate(LVR)['r']) == 2, 'livre illisible : refait'); ctx.close()
    ctx, g, er = new(1280, 720); ctx.route('**/evo.js', lambda q: q.abort()); g.reload(); W_(g, 600); ouvre(g); g.click('.vg[data-c=Garen]'); g.wait_for_selector('.ins i.gr'); chk(not er, f'sans evo.js {er}'); ctx.close()
    # 7. place : 4 tailles, tous les champions
    for W, H, ph in ((1920, 1080, 0), (1280, 720, 0), (2560, 1440, 0), (1600, 1000, 0), (873, 393, 1)):
        ctx, g, er = new(W, H, bool(ph), reduced_motion='reduce'); ouvre(g); W_(g, 500); bad = set(g.evaluate(GEO)); nb = 0
        if ph: chk(g.locator('.vg').count() == 36, 'téléphone : 36')
        g.screenshot(path=os.path.join(srv.SHOTS, f'livre_{W}.png'))
        while not g.is_disabled('#dxb'): g.click('#dxb'); bad |= set(g.evaluate(GEO))
        g.click('[data-l=A]'); g.click('.vg[data-c=Aatrox]'); g.wait_for_selector('.pag h2')
        for i in range(173 if W in (1920, 873) else 25):
            nb += 1; bad |= {g.inner_text('.pag h2') + ' ' + x for x in g.evaluate(GEO)}
            if g.is_disabled('#dxb'): break
            nom = g.inner_text('.pag h2'); g.click('#dxb'); g.wait_for_function("n=>{const h=document.querySelector('.pag h2');return h&&h.innerText!==n}", arg=nom)
        chk(not bad, f'{W}×{H} : {len(bad)} défauts {sorted(bad)[:8]}'); chk(nb >= 25, f'{W} : {nb} champions'); chk(not er, f'{W} erreurs {er}'); ctx.close()
    # 8. hors connexion
    ctx = b.new_context(viewport={'width': 1280, 'height': 720}); g = ctx.new_page(); g.goto(URL); g.evaluate('navigator.serviceWorker.ready'); g.wait_for_timeout(5000); chk(g.evaluate("async()=>{const c=await caches.open((await caches.keys()).find(k=>/^nz-v/.test(k)));return (await Promise.all(['livre','livre-g','livre-d','livre-tel','livre-g-tel','livre-d-tel'].map(n=>c.match('img/livre/'+n+'.webp')))).every(Boolean)}"), 'livre dans le cache'); ctx.close(); b.close()
print(f't_livre : {ok} OK, {fail} échec(s)')
