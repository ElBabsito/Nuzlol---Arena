# Évolutions (22/12) : lignée tirée puis suivie, choix dans l'arbre (top 1, shiny), instable (surmené, bouclier, délaissé), top 1 qui efface, Légende jamais instable,
# paliers sans évolution, anciens runs, rechargements, fichiers manquants, affichages (Équipe, fiche, journal), tailles d'écran, sons.
import json, random, srv
from playwright.sync_api import sync_playwright
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'; KEY = 'nuzlocke-arena-v2'
import os
LIN = json.load(open(os.path.join(srv.ROOT, 'lignees.json')))
def mk(w, order=None, **k):
    log = []; g = 0
    for c in order or [c for c in w for _ in range(w[c])]: g += 1; log.insert(0, {'c': c, 'r': 'V', 't': 'x', 'h': g, 'sk': 0})
    r = {'f2': 1, 'ev2': 1, 'n': 1, 'start': 'x', 'team': list(w), 'dead': [], 'active': list(w)[0], 'wins': g, 'losses': 0, 'caps': 0, 'capMiss': 99, 'camps': [10, 20, 30, 40], 'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': {c: 'AP' for c in w}}
    r.update(k); return r
def lin(c, i=0): return {c: LIN[c]['l'][i]}
def st(p): return p.evaluate(f"JSON.parse(localStorage.getItem('{KEY}')).run")
def put(p, r): p.evaluate(f"r=>localStorage.setItem('{KEY}',JSON.stringify({{run:r}}))", r); p.reload(); p.wait_for_timeout(450)
def new(b, W, H, rm=True, opts='{"sfx":false,"vib":false}', fast=12, **k):
    c = b.new_context(viewport={'width': W, 'height': H}, reduced_motion='reduce' if rm else 'no-preference', has_touch=W < 1000, **k); srv.routes(c, evo=True)
    c.add_init_script(f"window.__nzEvoFast={fast};window.__nzSnd=[];localStorage.setItem('nuzlocke-arena-opts','{opts}')"); p = c.new_page(); er = []; p.on('pageerror', lambda e: er.append(str(e))); p.set_default_timeout(20000); p.goto(URL); return c, p, er
def note(p, c, res='W'):
    p.click('#cur'); p.wait_for_timeout(120)
    if p.locator('.pk').count(): p.click(f'.pk[data-c={c}]')
    p.click({'W': '#gW', 'T': '#gT', 'L': '#gL'}[res]); p.wait_for_timeout(120)
    if res == 'T': p.click('#bOk')
    if res == 'L': p.click('button:has-text("Oui, défaite")')
def suite(p, choisir=0):
    """laisse passer les évolutions ; renvoie ce qui a été vu"""
    vu = []
    for _ in range(80):
        p.wait_for_timeout(110)
        if p.locator('.li >> nth=0').is_visible():
            L = [x.inner_text().replace('\n', ' ') for x in p.locator('.li b').all()]; vu.append(('arbre', len(L), L)); k = p.locator('.li').nth(min(choisir, len(L) - 1)); k.click()
            if p.locator('.ear:not(.pris)').count(): k.click()
            p.wait_for_selector('.ecv[role=img]'); continue
        if p.locator('#evGo').is_visible():
            vu.append(('anim', p.evaluate("document.querySelector('.efin').className.split(' ')[1]"), p.inner_text('.efin'), p.evaluate("(document.querySelector('.efin .evb')||{}).textContent||''"))); p.click('#evGo'); p.wait_for_timeout(120); continue
        if p.is_hidden('#ov') and not st(p).get('evq'): 
            p.wait_for_timeout(330)
            if p.is_hidden('#ov'): return vu
    chk(False, f'suite bloquée {vu}'); return vu
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    # ---------- 1. scénarios de règles (PC, animations réduites pour aller vite) ----------
    c, p, er = new(b, 1440, 900)
    B4 = {'Garen': 0, 'Jinx': 0}
    def cas(nom, run, champ, res='W', ch=0): put(p, run); note(p, champ, res); return suite(p, ch), st(p)
    v, r = cas('première', mk({'Warwick': 2, 'Garen': 1}), 'Warwick')
    chk(len(v) == 1 and v[0][0:2] == ('anim', 'nor') and r['lin']['Warwick'] in LIN['Warwick']['l'] and r['skin']['Warwick'] == r['lin']['Warwick']['s'][0] and not r.get('ux') and r['log'][0]['evo'] == [3, 0, r['skin']['Warwick']], f'3 victoires : lignée au hasard, évolution normale {v}')
    seen = set()
    for _ in range(10): v, r = cas('hasard', mk({'Warwick': 2, 'Garen': 1}), 'Warwick'); seen.add(r['skin']['Warwick'])
    chk(len(seen) > 1, f'lignée tirée au hasard {seen}')
    seen = set()
    for _ in range(30): v, r = cas('hasard 4', mk({'Yasuo': 2, 'Garen': 1}), 'Yasuo'); seen.add(r['lin']['Yasuo']['n'])
    chk(len(seen) == 4 and len(v) == 1, f'4 lignées : toutes possibles au hasard {seen}')
    put(p, mk({'Yasuo': 2, 'Garen': 1}, evq=[{'c': 'Yasuo', 'p': 3, 'h': 3, 'ch': 1, 'b': [2, 0, 1]}])); v = suite(p) if p.locator('.li').count() else None
    if v: chk(v[0][2] == [LIN['Yasuo']['l'][i]['n'] for i in (0, 1, 2)], f'ancien choix en attente : remis dans l\'ordre {v}')
    v, r = cas('2 victoires', mk({'Warwick': 1, 'Garen': 1}), 'Warwick'); chk(not v and not r.get('lin'), '2 victoires : pas d\'évolution')
    for x, mot in (('s', 'Surmenage'), ('b', 'Bouclier'), ('d', 'Délaissé')):
        for pal in (3, 5):
            v, r = cas('instable', mk({'Warwick': pal - 1, 'Garen': 1}, fau={'Warwick': x}, **({'lin': lin('Warwick'), 'evp': {'Warwick': 3}, 'skin': {'Warwick': LIN['Warwick']['l'][0]['s'][0]}} if pal == 5 else {})), 'Warwick'); n = r['skin']['Warwick']
            chk(len(v) == 1 and v[0][1] == 'ins' and mot in v[0][3] and mot not in v[0][2] and '?' not in v[0][2] and ('Rattrapage à 5' in v[0][3] if pal == 3 else 'À 7 victoires' in v[0][3]) and v[0][2].startswith('Warwick\n') and v[0][2].count('Warwick') == 1 and r['ux']['Warwick'][str(n)][0] == x and r['ux']['Warwick'][str(n)][3] == pal and not (r.get('fau') or {}).get('Warwick') and r['log'][0]['evo'] == [pal, x, n], f'instable {x} à {pal} {v} {r.get("ux")}')
    v, r = cas('top efface', mk({'Yasuo': 2, 'Garen': 1}, fau={'Yasuo': 's'}), 'Yasuo', 'T', 1)
    chk([x[0] for x in v] == ['arbre', 'anim'] and v[0][1] == len(LIN['Yasuo']['l']) == 4 and v[0][2] == [l['n'] for l in LIN['Yasuo']['l']] and v[1][1] == 'nor' and not r.get('ux'), f'top 1 : choix de la lignée (toutes les branches, dans l’ordre de l’atelier, sur {len(LIN["Yasuo"]["l"])}) et faute effacée {v}')
    chk(r['lin']['Yasuo']['n'] == v[0][2][1], f'la branche cliquée est suivie {r["lin"]} {v[0][2]}')
    v, r = cas('top avant', mk({'Warwick': 2, 'Garen': 1}, fau={'Warwick': 'd'}, tp={'Warwick': 1}), 'Warwick'); chk([x[0] for x in v] == ['arbre', 'anim'] and v[1][1] == 'nor' and not r['tp'].get('Warwick'), f'top 1 plus tôt dans le palier : pareil {v}')
    v, r = cas('top lignée fixée', mk({'Warwick': 4, 'Garen': 1}, lin=lin('Warwick', 1), evp={'Warwick': 3}, skin={'Warwick': LIN['Warwick']['l'][1]['s'][0]}), 'Warwick', 'T'); chk([x[0] for x in v] == ['anim'] and r['skin']['Warwick'] == LIN['Warwick']['l'][1]['s'][1], f'lignée déjà fixée : top 1 ne redemande pas {v}')
    v, r = cas('shiny', mk({'Warwick': 2, 'Garen': 1}, shiny={'Warwick': 1}, fau={'Warwick': 's'}), 'Warwick'); chk([x[0] for x in v] == ['arbre', 'anim'] and v[1][1] == 'shy' and not r.get('ux'), f'shiny : choisit sa lignée, jamais instable {v}')
    A = next(i for i, l in enumerate(LIN['Ahri']['l']) if l['s'][2] >= 0)
    v, r = cas('légende', mk({'Ahri': 6, 'Garen': 1}, lin=lin('Ahri', A), evp={'Ahri': 5}, skin={'Ahri': LIN['Ahri']['l'][A]['s'][1]}, fau={'Ahri': 'b'}, ux={'Ahri': {str(LIN['Ahri']['l'][A]['s'][1]): ['b', 0, 'feu', 5]}}), 'Ahri')
    chk(len(v) == 1 and v[0][1] == 'leg' and 'Légende' not in v[0][2] and 'instable' not in v[0][2] and r['skin']['Ahri'] == LIN['Ahri']['l'][A]['s'][2], f'7 victoires : Légende, jamais instable {v}')
    Zs = [1, 28, -1]  # lignée d'essai sans évolution à 7 (indépendante des choix de l'atelier)
    v, r = cas('7 sans évolution', mk({'Zeri': 6, 'Garen': 1}, lin={'Zeri': {'s': Zs, 'e': ['ombre', 'ombre', None], 'n': 'Lignée d’essai'}}, evp={'Zeri': 5}, skin={'Zeri': Zs[1]}, ux={'Zeri': {str(Zs[1]): ['b', Zs[0], 'ombre', 5]}}), 'Zeri'); chk(not v and r['skin']['Zeri'] == Zs[1] and not r['ux']['Zeri'] and r['evp']['Zeri'] == 7, f'7 sans skin de Légende : pas d\'animation, l\'image guérit {v} {r.get("ux")}')
    p.click('.fb[data-p=team]'); chk(p.locator('.pnw.leg[data-c=Zeri]').count() == 1 and p.locator('.evt').count() == 0, 'cadre légendaire quand même')
    # ancien run : une seule évolution de rattrapage
    old = mk({'Warwick': 5, 'Garen': 7, 'Lux': 1}); old.pop('ev2'); old['skin'] = {'Garen': 3}
    v, r = cas('ancien', old, 'Warwick'); chk(len(v) == 1 and r['evp']['Warwick'] == 5 and r['skin']['Warwick'] == r['lin']['Warwick']['s'][1] and r['skin']['Garen'] == 3, f'ancien run : une évolution, la plus haute ; le skin choisi des autres reste {v} {r["skin"]}')
    note(p, 'Garen'); v = suite(p); r = st(p); chk(len(v) == 1 and v[0][1] == 'leg' and r['skin']['Garen'] in r['lin']['Garen']['s'], f'ancien run : Légende au rattrapage {v}')
    note(p, 'Garen'); chk(not suite(p), 'pas deux fois')
    # bonus de rang : 2 → 5 d'un coup, deux évolutions à la suite
    v, r = cas('mentor', mk({'Warwick': 2, 'Garen': 1}, pb={'Warwick': 2}, fau={'Warwick': 's'}), 'Warwick'); chk([x[1] for x in v] == ['ins', 'nor'] and r['evp']['Warwick'] == 5, f'deux paliers d\'un coup {v}')
    # sources des fautes, en jouant
    put(p, mk({'Warwick': 1, 'Garen': 0, 'Jinx': 0}, bon={'bouclier': 1})); note(p, 'Warwick', 'L'); p.wait_for_timeout(500); r = st(p); chk(r['fau'] == {'Warwick': 'b'} and 'Warwick' in r['team'], f'bouclier = faute {r.get("fau")}')
    p.click('.fb[data-p=team]'); p.click('.pnw[data-c=Warwick]'); chk('menacée' in p.inner_text('.pne') and p.locator('.evt.al').count() == 1, 'Équipe : évolution menacée'); p.hover('.evt'); p.wait_for_timeout(400); q = p.locator('#evB').bounding_box(); chk('Un top 1' in p.inner_text('#evB') and q['x'] >= 0 and q['x'] + q['width'] <= 1440, 'bulle de la menace'); p.click('#fClose')
    put(p, mk({'Warwick': 0, 'Garen': 0, 'Jinx': 0}))
    for _ in range(3): note(p, 'Warwick'); p.wait_for_timeout(450)
    v = suite(p) if p.is_visible('#ov') else []; r = st(p); chk(v and v[0][1] == 'ins' and 'Surmenage' in v[0][3] or (r.get('ux') or {}).get('Warwick'), f'surmené à la 3e game de suite = évolution instable {v}')
    put(p, mk({'Warwick': 2, 'Garen': 1, 'Jinx': 1}, idle={'Warwick': 7})); note(p, 'Garen'); p.wait_for_timeout(400); r = st(p); chk(r['fau'] == {'Warwick': 'd'}, f'délaissé = faute {r.get("fau")}')
    note(p, 'Warwick'); chk(not suite(p) and st(p)['fau'] == {'Warwick': 'd'}, 'retrouvailles : ne compte pas pour les rangs, la faute reste')
    note(p, 'Warwick'); v = suite(p); chk(v and v[0][1] == 'ins' and 'Délaissé' in v[0][3], f'puis évolution inachevée {v}')
    # affichage de l'instable : Équipe, bulle, rang, journal, images
    p.wait_for_function("document.querySelector('img[data-ix]')&&document.querySelector('img[data-ix]').src.startsWith('blob:')", timeout=30000); chk(True, 'petits ronds : image abîmée')
    p.click('.fb[data-p=team]'); p.click('.pnw[data-c=Warwick]'); chk('Évolution instable' in p.inner_text('.pne') and p.locator('.pnk.bad').count() == 1 and p.locator('.pnk').nth(2).evaluate("e=>e.classList.contains('bad')"), 'Équipe : « Évolution instable ? » et rang 3 en rouge')
    p.locator('.pnk').nth(2).click(); chk('Évolution instable : délaissé' in p.inner_text('.pnp'), 'raison sur le rang'); p.wait_for_function("document.querySelector('.pnw[data-c=Warwick] .pni').getAttribute('style').includes('blob:')", timeout=30000)
    chk(p.locator('canvas.pnf').count() == 0, 'animations réduites : image fixe'); p.click('#fClose')
    p.click('.fb[data-p=journal]'); chk(p.locator('.jev.x').count() == 1 and 'délaissé' in p.inner_text('.jev.x'), 'raison dans le journal'); p.keyboard.press('Escape')
    # rechargements
    put(p, mk({'Yasuo': 2, 'Garen': 1})); note(p, 'Yasuo', 'T'); p.wait_for_selector('.li'); q0 = st(p)['evq']; L0 = p.locator('.li b').all_inner_texts(); p.keyboard.press('Escape'); p.keyboard.press('Tab'); p.mouse.click(5, 5); p.wait_for_timeout(200); chk(p.locator('.li').count() == 4, 'arbre : ni Échap, ni Tab, ni clic à côté')
    p.reload(); p.wait_for_selector('.li'); chk(p.locator('.li b').all_inner_texts() == L0 and st(p)['evq'] == q0, 'rechargé pendant le choix : mêmes branches'); suite(p); r = st(p); chk(r['evp']['Yasuo'] == 3 and r['skin'].get('Yasuo') and not r.get('evq'), 'choix terminé après rechargement')
    put(p, mk({'Warwick': 2, 'Garen': 1})); note(p, 'Warwick'); p.wait_for_selector('#evGo'); p.reload(); p.wait_for_timeout(1500); r = st(p); chk(r['skin'].get('Warwick') and not r.get('evq') and p.is_hidden('#ov'), 'rechargé pendant l\'animation : évolution gardée, pas rejouée')
    # mort avec une évolution en attente, champion à une branche
    chk(not er, f'erreurs {er[:3]}'); c.close()
    for W, H in ((1920, 1080), (1280, 577), (390, 844)):
        c, p, er = new(b, W, H); put(p, mk({'Yasuo': 2, 'Garen': 1}, fau={'Yasuo': 's'})); note(p, 'Yasuo'); p.wait_for_selector('.efin .evt'); p.wait_for_timeout(500); hid = p.is_hidden('.evb'); (p.hover if W > 1000 else p.tap)('.efin .evt'); p.wait_for_timeout(400)
        z = p.evaluate("()=>{const r=document.querySelector('.evb').getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}"); chk(hid and p.is_visible('.evb') and z and not er, f'{W}x{H} cause au survol ou au toucher'); c.close()
    # ---------- 2. fichiers manquants ----------
    c, p, er = new(b, 1440, 900); c.route('**/lignees.json', lambda r: r.abort()); put(p, mk({'Warwick': 2, 'Garen': 1})); note(p, 'Warwick'); p.wait_for_timeout(900); r = st(p); chk(p.is_hidden('#ov') and len(r['evq']) == 1 and not r.get('lin'), 'lignées pas chargées : le jeu continue, évolution en attente')
    c.unroute('**/lignees.json'); note(p, 'Garen'); v = suite(p); chk(len(v) == 1 and st(p)['evp']['Warwick'] == 3, f'jouée après la game suivante {v}'); chk(not er, f'erreurs {er[:3]}'); c.close()
    c, p, er = new(b, 1440, 900, rm=False); c.route('**/evo.js', lambda r: r.abort()); put(p, mk({'Yasuo': 2, 'Garen': 1}, fau={'Yasuo': 's'})); note(p, 'Yasuo'); v = suite(p); r = st(p); chk(len(v) == 1 and v[0][1] == 'ins', f'moteur absent : image simple et raison {v}'); p.click('.fb[data-p=team]'); p.wait_for_timeout(500); chk('instable' in p.inner_text('.pne') and not er, f'Équipe sans moteur {er[:2]}'); c.close()
    # ---------- 3. vraies animations et tailles d'écran ----------
    GEO = "()=>{const W=innerWidth,H=innerHeight,R=e=>e.getBoundingClientRect(),o=e=>{const r=R(e);return r.left<-1||r.top<-1||r.right>W+1||r.bottom>H+1},T=[...document.querySelectorAll('.efin h2,.efin p,#evGo,.li,.li b,.ear h2,.ear .ra')].filter(e=>e.offsetParent),g=document.getElementById('evGo'),hit=g?[...document.querySelectorAll('.efin h2,.efin p')].some(e=>{const s=document.createRange();s.selectNodeContents(e);const a=s.getBoundingClientRect(),b=R(g);return a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom}):false;return {out:T.filter(o).map(e=>e.className||e.tagName),hit,scroll:document.documentElement.scrollWidth>W}}"
    for W, H in ((1920, 1080), (1280, 720), (2560, 1080), (390, 844), (360, 640), (844, 390)):
        c, p, er = new(b, W, H, rm=False)
        put(p, mk({'Yasuo': 2, 'Garen': 1})); note(p, 'Yasuo', 'T'); p.wait_for_selector('.li'); p.wait_for_timeout(900); g = p.evaluate(GEO); chk(not g['out'] and not g['scroll'], f'{W}x{H} arbre {g}')
        li = p.locator('.li').nth(2)
        if W < 1000:
            li.tap(); p.wait_for_timeout(500); chk(p.locator('.li.on').count() == 1 and p.locator('.pris').count() == 0, f'{W}x{H} premier appui : montre'); g = p.evaluate(GEO); chk(not g['out'], f'{W}x{H} branche agrandie {g}'); p.screenshot(path=f'{srv.SHOTS}/evo_arbre_{W}x{H}.png'); li.tap()
        else:
            li.hover(); p.wait_for_timeout(500); chk(p.locator('.li.on').count() == 1, f'{W}x{H} survol'); g = p.evaluate(GEO); chk(not g['out'], f'{W}x{H} branche agrandie {g}'); p.screenshot(path=f'{srv.SHOTS}/evo_arbre_{W}x{H}.png'); li.click()
        p.wait_for_selector('#evGo', timeout=60000); p.click('#evGo'); p.wait_for_timeout(300)
        for x in 'sbd':
            put(p, mk({'MissFortune': 2, 'Garen': 1}, fau={'MissFortune': x})); note(p, 'MissFortune'); p.wait_for_selector('#evGo', timeout=60000); p.wait_for_timeout(1800); g = p.evaluate(GEO); chk(not g['out'] and not g['hit'] and not g['scroll'], f'{W}x{H} fin {x} {g}'); p.screenshot(path=f'{srv.SHOTS}/evo_{x}_{W}x{H}.png'); p.click('#evGo'); p.wait_for_timeout(300)
        if W >= 1024:
            p.click('.fb[data-p=team]'); p.click('.pnw[data-c=MissFortune]'); p.wait_for_timeout(900); chk(p.locator('canvas.pnf').count() == 1 and p.evaluate("(()=>{const c=document.querySelector('canvas.pnf'),d=c.getContext('2d').getImageData(600,300,8,8).data;return d[3]>0})()"), f'{W}x{H} Équipe : image animée')
        elif H > W:
            p.click('.fb[data-p=team]'); p.click('.cw[data-c=MissFortune]'); p.wait_for_timeout(600); chk('instable' in p.inner_text('#fEv'), f'{W} fiche : raison'); a = p.locator('#fEv').bounding_box(); e = p.locator('.pj em').first.bounding_box(); chk(a['y'] >= e['y'] + e['height'] - 1, f'{W} fiche : la raison ne chevauche pas la frise'); p.screenshot(path=f'{srv.SHOTS}/evo_fiche_{W}.png')
        chk(not er, f'{W}x{H} erreurs {er[:3]}'); c.close()
    # ---------- 4. tous les éléments, vraie vitesse et sons ----------
    c, p, er = new(b, 1280, 720, rm=False, opts='{"sfx":true,"vib":false,"amb":false,"vs":80}', fast=1); vus = set()
    for ch, br in [(k, i) for e in ('feu', 'glace', 'nature', 'ombre', 'machine', 'etoiles', 'eau', 'lumiere', 'acier', 'victoire', 'farce') for k, i in [next((k, i) for k in LIN for i, l in enumerate(LIN[k]['l']) if l['e'][0] == e)]]:
        put(p, mk({ch: 2, 'Garen' if ch != 'Garen' else 'Lux': 1}, lin=lin(ch, br), **({'fau': {ch: random.choice('sbd')}} if random.random() < .5 else {}))); p.mouse.click(5, 5); p.wait_for_timeout(900); note(p, ch); p.wait_for_selector('#evGo', timeout=90000); n = [x[0] for x in p.evaluate('window.__nzSnd')]; vus |= {x.split(':')[1] for x in n if x.startswith('evo:')}; chk('palier' not in n, f'{ch} : pas de double son {n}'); p.click('#evGo'); p.wait_for_timeout(300)
    chk(len(vus) == 11 and not er, f'11 éléments joués avec le son {vus} {er[:3]}'); c.close(); b.close()
print(f't_evolutions : {ok}/{ok + fail}'); raise SystemExit(1 if fail else 0)
