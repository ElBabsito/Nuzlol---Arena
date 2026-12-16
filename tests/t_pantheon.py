# Panthéon : toutes les runs (en cours, sommet, chute, abandon), fiche détaillée, montagne souvenir, « Rejouer l'ascension »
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
T5 = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, team=None, dead=(), n=None):
    team = list(T5 if team is None else team); log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)] if team else 'Ahri', 'r': 'V', 't': '07/12 21:%02d' % (i % 60), 'h': i, **({'top': 1} if i % 7 == 0 else {})})
        if i % 3 == 0: log.append({'c': 'Nami', 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    r = {'start': '07/12 20:00', 'team': team, 'dead': [{'c': c, 't': 'x'} for c in dead], 'active': team[0] if team else None, 'wins': g, 'losses': 0,
         'caps': g // 3, 'camps': [x for x in (10, 20, 30, 40) if x <= g], 'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': {}}
    if n: r['n'] = n
    return r
st = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
pn = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{PK}')||'null')")
def reset(pg, run=None, pan=None):
    pg.evaluate("([a,b,k,p])=>{localStorage.removeItem(k);localStorage.removeItem(p);if(a)localStorage.setItem(k,JSON.stringify({run:a}));if(b)localStorage.setItem(p,JSON.stringify(b))}", [run, pan, SK, PK])
    pg.reload(); pg.wait_for_timeout(450)
def hide(pg): pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
def btn(pg, t): pg.locator('#ovBody button', has_text=t).first.click(); pg.wait_for_timeout(250)
def lose_now(pg):
    pg.click('#cur'); pg.wait_for_timeout(200); pg.click('#gL'); pg.wait_for_timeout(200); btn(pg, 'Oui, défaite'); pg.wait_for_timeout(300)
def open_pan(pg):
    if pg.is_visible('#fab'): pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(250); pg.click('[data-t=pan]')
    else: pg.click('#panHome')
    pg.wait_for_timeout(300)
NOOVER = "()=>[...document.querySelectorAll('#ovBody,.prow,.rf,.pvw,.rteam,.mom li')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className||e.id)"

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(service_workers='block', viewport={'width': 360, 'height': 740}, has_touch=True); srv.routes(ctx)
    ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
    ctx.add_init_script("window.__nzRp=80")  # remontée accélérée pour le test (vraie vitesse vérifiée plus bas)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
    pg.goto(URL); pg.wait_for_timeout(400)

    # 1. la run déjà commencée devient la n°1 ; elle est « en cours », pas encore gardée
    reset(pg, mk(12))
    chk(st(pg)['n'] == 1 and pn(pg)['next'] == 2 and pn(pg)['runs'] == [], f"run en cours = n°1 ({st(pg).get('n')}, {pn(pg)})")
    reset(pg, mk(12, n=1), {'next': 2, 'runs': []}); chk(st(pg)['n'] == 1 and pn(pg)['next'] == 2, 'numéro stable au rechargement')
    open_pan(pg)
    chk(pg.locator('.prow').count() == 1 and pg.locator('.prow.pcur').count() == 1, 'liste : seulement la run en cours')
    chk('En cours' in pg.inner_text('.prow') and '12 games sur 50' in pg.inner_text('.prow'), 'ligne en cours : ' + pg.inner_text('.prow'))
    chk(pg.inner_text('[data-t=pan]') == 'Panthéon (1)', 'onglet : ' + pg.inner_text('[data-t=pan]'))
    chk(pg.inner_text('[data-t=log]') == 'Carnet', 'onglet Carnet raccourci')
    pg.click('.prow.pcur'); pg.wait_for_timeout(300); chk(pg.is_hidden('#ov'), 'toucher la run en cours ferme le Journal')

    # 2. chute : la run est gardée une seule fois, avec tout son contenu
    reset(pg, mk(1, team=['Ahri'], n=1), {'next': 2, 'runs': []}); hide(pg)
    lose_now(pg)
    P = pn(pg); chk(len(P['runs']) == 1 and P['runs'][0]['st'] == 'fall' and P['runs'][0]['n'] == 1, f'chute gardée : {[(x["n"], x["st"]) for x in P["runs"]]}')
    a = P['runs'][0]['r']; chk(a['losses'] == 1 and len([l for l in a['log'] if l['r'] == 'D']) == 1 and a['dead'][0]['c'] == 'Ahri', 'copie complète de la run tombée')
    chk('Run terminé' in pg.inner_text('#ovBody'), 'fenêtre de fin toujours là')
    pg.reload(); pg.wait_for_timeout(500); chk(len(pn(pg)['runs']) == 1, 'pas de double enregistrement au rechargement')
    btn(pg, 'Nouveau run') if pg.is_visible('#ovBody button') else None
    pg.evaluate(f"localStorage.setItem('{SK}',JSON.stringify({{run:null}}))"); pg.reload(); pg.wait_for_timeout(400)
    chk(pg.is_visible('#panHome') and 'Panthéon (1 run)' in pg.inner_text('#panHome'), 'bouton Panthéon sur l\'accueil')
    pg.click('#start'); pg.wait_for_selector('#pkOk'); pg.click('.cw >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(450); pg.click('.cw >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(450); pg.click('#duoGo'); pg.wait_for_timeout(300)
    chk(st(pg)['n'] == 2 and pn(pg)['next'] == 3, f"nouvelle run = n°2 ({st(pg).get('n')})")

    # 3. run tombée sans avoir été gardée (ancienne version) : rattrapée au chargement
    reset(pg, mk(5, team=[], dead=['Ahri'], n=4), {'next': 5, 'runs': []})
    chk([x['st'] for x in pn(pg)['runs']] == ['fall'], 'chute rattrapée au chargement')

    # 4. sommet
    reset(pg, mk(49, n=7), {'next': 8, 'runs': []}); hide(pg)
    pg.click('#cur'); pg.wait_for_timeout(200); pg.click('#gW'); pg.wait_for_timeout(500)
    P = pn(pg); chk([(x['n'], x['st']) for x in P['runs']] == [(7, 'sum')], f'sommet gardé : {P["runs"] and P["runs"][0]["st"]}')
    chk('Sommet atteint' in pg.inner_text('#ovBody'), 'fenêtre du sommet')
    btn(pg, 'Nouveau run'); chk(st(pg) is None and pg.is_visible('#panHome'), 'retour à l\'accueil après le sommet')

    # 5. abandons
    reset(pg, mk(8, n=3), {'next': 4, 'runs': []}); hide(pg)
    pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(200); pg.click('#quit'); pg.wait_for_timeout(200)
    t = pg.inner_text('#ovBody'); chk('Panthéon' in t and 'effacée' not in t, 'texte d\'abandon mis à jour')
    chk([x.inner_text() for x in pg.locator('#ovBody button').all()] == ['Annuler', 'Sans garder', 'Abandonner et garder'], '3 boutons d\'abandon')
    btn(pg, 'Abandonner et garder'); chk([(x['n'], x['st']) for x in pn(pg)['runs']] == [(3, 'ab')] and st(pg) is None, 'abandon gardé')
    reset(pg, mk(8, n=3), {'next': 4, 'runs': []}); hide(pg)
    pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(200); pg.click('#quit'); pg.wait_for_timeout(200); btn(pg, 'Sans garder')
    chk(pn(pg)['runs'] == [] and st(pg) is None, 'abandon sans garder')
    reset(pg, mk(0, team=['Ahri'], n=3), {'next': 4, 'runs': []}); hide(pg)
    pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(200); pg.click('#quit'); pg.wait_for_timeout(200)
    chk([x.inner_text() for x in pg.locator('#ovBody button').all()] == ['Annuler', 'Abandonner'], 'game 0 : 2 boutons')
    btn(pg, 'Abandonner'); chk(pn(pg)['runs'] == [], 'run sans game jamais gardée')

    # 6. liste, records, fiche, montagne souvenir, rejouer, retirer
    runs = []
    R = [(4, 'sum', mk(50, n=4)), (3, 'fall', mk(47, team=[], dead=['Nami', 'Jhin', 'Vayne', 'Sona', 'Darius'], n=3)), (2, 'ab', mk(8, n=2)), (1, 'fall', mk(19, team=[], dead=['Ashe', 'Annie'], n=1))]
    for n, s, r in R:
        if s == 'fall':
            r['losses'] = len(r['dead']); r['wins'] -= len(r['dead'])
            for k, d in enumerate(r['dead']):
                h = r['log'][0]['h'] if k == 0 else 3 + k * 5
                for l in r['log']:
                    if l['h'] == h and l['r'] == 'V': l['r'] = 'D'; l['c'] = d['c']; l.pop('top', None)
        runs.append({'n': n, 'st': s, 'end': '09/12 23:10', 'r': r})
    PAN = {'next': 6, 'runs': runs}
    for W, H in ((320, 640), (360, 740), (412, 915)):
        pg.set_viewport_size({'width': W, 'height': H})
        reset(pg, mk(23, n=5), PAN); hide(pg); open_pan(pg)
        rec = [x.inner_text().split('\n')[0] for x in pg.locator('.prec div').all()]
        chk(rec == ['5', '1', '47'], f'{W} records : {rec}')
        chk([x.get_attribute('data-n') for x in pg.locator('.prow').all()] == ['5', '4', '3', '2', '1'], f'{W} ordre des runs')
        chk([x.inner_text() for x in pg.locator('.prow .pst').all()] == ['En cours', 'Sommet', 'Chute', 'Abandon', 'Chute'], f'{W} statuts')
        chk(pg.locator('.prow .mm').count() == 5, f'{W} petites montagnes')
        chk(pg.evaluate(NOOVER) == [], f'{W} liste : débordement {pg.evaluate(NOOVER)}')
        hts = pg.evaluate("[...document.querySelectorAll('.prow')].map(e=>e.getBoundingClientRect().height)")
        chk(max(hts) < 130 and min(hts) > 60, f'{W} hauteur des lignes {hts}')
        if W == 360: pg.screenshot(path=os.path.join(srv.SHOTS, 'pantheon_liste.png'))
        pg.click('.prow[data-n="3"]'); pg.wait_for_timeout(700)
        t = pg.inner_text('.rf')
        for want in ('Run n°3', 'Chute · game 47', 'Du 07/12 au 09/12 · 47 games', 'Pilier de la cordée', 'Moments forts', 'Camp IV atteint · game 40', 'Dernière chute · Nami, game 47', 'Cordée · 0 debout, 5 tombés', 'Carnet de cordée', 'Retirer du Panthéon', "Rejouer l'ascension"):
            chk(want in t, f'{W} fiche : « {want} » absent')
        chk([x.inner_text().split('\n')[0] for x in pg.locator('.rst div').all()] == ['42', '5', str(len([l for l in runs[1]['r']['log'] if l.get('top') and l['r'] == 'V'])), '4'], f'{W} chiffres de la fiche')
        chk(pg.locator('.rf .log li').count() == len(runs[1]['r']['log']), f'{W} carnet complet')
        chk(pg.locator('#pvIn .nd').count() == 47 and pg.locator('#pvIn #cur, #pvIn .next').count() == 0, f'{W} aperçu : 47 médaillons, rien à jouer')
        chk(pg.locator('#pvIn .mk.fall').inner_text() == '✝ Tombé ici · game 47', f'{W} étiquette « Tombé ici »')
        vis = pg.evaluate("()=>{const m=document.querySelector('#pvIn .mk'),b=document.getElementById('pvw').getBoundingClientRect(),r=m.getBoundingClientRect();return r.top>=b.top&&r.bottom<=b.bottom&&r.left>=b.left-1&&r.right<=b.right+1}")
        chk(vis, f'{W} étiquette visible dans l\'aperçu')
        chk('sepia' in pg.evaluate("getComputedStyle(document.getElementById('pvIn')).filter"), f'{W} ton souvenir sur l\'aperçu')
        chk(pg.evaluate(NOOVER) == [], f'{W} fiche : débordement {pg.evaluate(NOOVER)}')
        if W == 360: pg.screenshot(path=os.path.join(srv.SHOTS, 'pantheon_fiche.png'))
        pg.click('#pvw'); pg.wait_for_timeout(600)
        chk(pg.is_visible('#souvW') and pg.is_hidden('#ov'), f'{W} montagne en grand')
        chk(pg.inner_text('#souvT') == 'Run n°3' and pg.inner_text('#souvS') == 'Chute · game 47', f'{W} bandeau du souvenir')
        chk('sepia' in pg.evaluate("getComputedStyle(document.getElementById('souvIn')).filter"), f'{W} ton souvenir en grand')
        chk(pg.locator('#souvIn .nd').count() == 47 and pg.locator('#souvIn .next').count() == 0, f'{W} souvenir en lecture seule')
        top = pg.evaluate("()=>{const a=document.elementFromPoint(innerWidth-30,25);return a&&a.closest('#souvW')?1:0}")
        chk(top == 1, f'{W} le souvenir couvre les boutons du haut')
        mk_vis = pg.evaluate("()=>{const r=document.querySelector('#souvIn .mk').getBoundingClientRect();return r.top>60&&r.bottom<innerHeight-60}")
        chk(mk_vis, f'{W} « Tombé ici » visible à l\'ouverture')
        pg.evaluate("document.querySelector('#souvIn .nd[data-g=\"30\"]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(150)
        pg.click('#souvIn .nd[data-g="30"]'); pg.wait_for_timeout(300)
        chk(pg.is_visible('#ov') and 'Game 30' in pg.inner_text('#ovBody'), f'{W} fiche de game depuis le souvenir')
        btn(pg, 'Fermer'); chk(pg.is_visible('#souvW'), f'{W} retour au souvenir')
        # Rejouer l'ascension
        pg.click('#souvRe'); pg.wait_for_timeout(900)
        a1 = pg.evaluate("[document.querySelectorAll('#souvIn .nd.rvon').length,document.getElementById('souvIn').classList.contains('rp'),document.getElementById('souvRe').disabled]")
        chk(a1[1] and a1[2] and 0 <= a1[0] < 47, f'{W} rejouer : départ {a1}')
        cp = pg.evaluate("[!document.getElementById('rpCap').hidden,document.getElementById('rpCap').textContent]")
        chk(cp[0] and 'Game ' in cp[1] and '/47' in cp[1] and ('Victoire' in cp[1] or 'Défaite' in cp[1] or '1re place' in cp[1]), f'{W} rejouer : bulle du champion {cp}')
        chk(pg.evaluate("document.querySelectorAll('#souvIn .cpx.rvon').length") <= pg.evaluate("document.querySelectorAll('#souvIn .nd.rvon').length"), f'{W} rejouer : pastilles de capture allumées avec leur game')
        s0 = pg.evaluate("document.getElementById('souv').scrollTop"); pg.wait_for_timeout(2200)
        a2 = pg.evaluate("[document.querySelectorAll('#souvIn .nd.rvon').length,document.getElementById('souv').scrollTop]")
        chk(a1[0] < a2[0] < 47 and a2[1] < s0, f'{W} rejouer : la caméra monte et les médaillons s\'allument {a1} → {a2}')
        pg.wait_for_timeout(5000)
        a3 = pg.evaluate("[document.getElementById('souvIn').classList.contains('rp'),document.querySelectorAll('#souvIn .nd').length,document.getElementById('souvRe').disabled]")
        chk(a3 == [False, 47, False], f'{W} rejouer : fin, tout visible {a3}')
        chk(pg.is_hidden('#rpCap'), f'{W} rejouer : bulle cachée à la fin')
        pg.click('#souvRe'); pg.wait_for_timeout(1200); pg.mouse.click(W // 2, H // 2); pg.wait_for_timeout(200)
        chk(not pg.evaluate("document.getElementById('souvIn').classList.contains('rp')"), f'{W} rejouer : un toucher arrête et montre tout')
        pg.click('#souvBack'); pg.wait_for_timeout(500)
        chk(pg.is_hidden('#souvW') and 'Run n°3' in pg.inner_text('.rf'), f'{W} retour à la fiche')
        pg.click('#rfReplay'); pg.wait_for_timeout(500); chk(pg.is_visible('#souvW') and pg.evaluate("document.getElementById('souvIn').classList.contains('rp')"), f'{W} « Rejouer » depuis la fiche')
        pg.click('#souvBack'); pg.wait_for_timeout(400)
        pg.click('#rfBack'); pg.wait_for_timeout(300); chk(pg.locator('.prow').count() == 5, f'{W} retour à la liste')
        # sommet et abandon
        pg.click('.prow[data-n="4"]'); pg.wait_for_timeout(600)
        chk(pg.locator('#pvIn .mk.sum').inner_text() == 'Sommet atteint !' and 'Sommet atteint · 5 champions debout' in pg.inner_text('.rf'), f'{W} fiche du sommet')
        pg.click('#rfBack'); pg.wait_for_timeout(300); pg.click('.prow[data-n="2"]'); pg.wait_for_timeout(600)
        chk(pg.locator('#pvIn .mk.ab').inner_text() == 'Abandonné ici · game 8' and 'Run abandonnée à la game 8' in pg.inner_text('.rf'), f'{W} fiche d\'abandon')
        if W == 360:
            pg.click('#pvw'); pg.wait_for_timeout(600); pg.screenshot(path=os.path.join(srv.SHOTS, 'pantheon_souvenir.png')); pg.click('#souvBack'); pg.wait_for_timeout(400)
        # retirer
        pg.click('#rfDel'); pg.wait_for_timeout(200); chk('Retirer la run n°2' in pg.inner_text('#ovBody'), f'{W} confirmation de retrait')
        btn(pg, 'Annuler'); chk('Run n°2' in pg.inner_text('.rf'), f'{W} annuler le retrait')
        pg.click('#rfDel'); pg.wait_for_timeout(200); btn(pg, 'Retirer')
        chk([x['n'] for x in pn(pg)['runs']] == [4, 3, 1] and pn(pg)['next'] == 6, f'{W} run retirée, numéros intacts')
        chk([x.get_attribute('data-n') for x in pg.locator('.prow').all()] == ['5', '4', '3', '1'], f'{W} liste après retrait')
        chk(pg.inner_text('.prec div >> nth=0').split('\n')[0] == '4', f'{W} records recalculés')
    # 6 bis. vraie vitesse de « Rejouer l'ascension » : 0,6 s par game
    c2 = b.new_context(service_workers='block', viewport={'width': 360, 'height': 740}, has_touch=True); srv.routes(c2)
    c2.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
    p2 = c2.new_page(); p2.goto(URL); p2.wait_for_timeout(300); reset(p2, None, PAN); open_pan(p2)
    p2.click('.prow[data-n="3"]'); p2.wait_for_timeout(600); p2.click('#rfReplay'); p2.wait_for_timeout(450 + 2900)
    lit = p2.evaluate("document.querySelectorAll('#souvIn .nd.rvon').length"); cap = p2.inner_text('#rpCap')
    chk(lit in (5, 6) and f'Game {lit}' in cap and f'{lit}/47' in cap, f'vitesse 0,6 s / game : {lit} médaillons après ~3 s (attendu 5, 6 toléré), bulle « {cap} »')
    c2.close()
    # 7. beaucoup de runs : taille et vitesse
    big = {'next': 301, 'runs': [{'n': 300 - i, 'st': ['sum', 'fall', 'ab'][i % 3], 'end': '09/12 23:10', 'r': mk(50 if i % 3 == 0 else 30, n=300 - i)} for i in range(300)]}
    reset(pg, None, big)
    size = pg.evaluate(f"localStorage.getItem('{PK}').length"); chk(size < 2_500_000, f'300 runs : {size} caractères')
    t0 = pg.evaluate("performance.now()"); open_pan(pg); t1 = pg.evaluate("performance.now()")
    chk(pg.locator('.prow').count() == 300 and t1 - t0 < 1500, f'300 runs : liste en {t1 - t0:.0f} ms')
    pg.click('.prow >> nth=150'); pg.wait_for_timeout(600); chk(pg.locator('.rf').count() == 1, 'fiche d\'une run au milieu de 300')
    chk(not errs, f'erreurs JS : {errs}')
    b.close()
print(f't_pantheon : {ok} OK, {fail} échec(s)')
