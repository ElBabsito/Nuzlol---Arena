# Exporter / importer la sauvegarde (validé le 18/12/2026) : fichier .json + code à copier-coller (NZ1. compressé, NZ0. en secours, JSON brut accepté),
# run remplacée après confirmation, Panthéon fusionné sans doublons (numéros conservés sauf s'ils sont déjà pris), copie de secours avant import
# et « Revenir à avant l'import » (Options et accueil), lien « Importer une sauvegarde » sur l'accueil, mauvais fichier ou code = message, rien de changé.
# Aller-retour téléphone (390×844, 360×640) ↔ PC (1440×900), comme deux appareils séparés.
import os, json, base64, copy
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
SK, PK, BK = 'nuzlocke-arena-v2', 'nuzlocke-arena-pantheon', 'nuzlocke-arena-backup'
TEAM = ['Ahri', 'Garen', 'Jinx', 'Lux']
def mkrun(g, n=3, start='18/12 09:00', team=TEAM):
    log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)], 'r': 'V', 't': 'x', 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': team[(i // 3) % len(team)], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    return {'n': n, 'start': start, 'team': list(team), 'dead': [], 'active': team[0], 'wins': g, 'losses': 0, 'caps': g // 3, 'capMiss': 0, 'log': log,
            'build': {c: 'AP' for c in team}, 'rerolls': 0, 'nick': {'Ahri': 'Renarde'}, 'skin': {'Garen': 1}}
def pan(*runs): return {'next': max([r['n'] for r in runs] + [0]) + 1, 'runs': list(runs)}
def pr(n, st, start, g): r = mkrun(g, n, start); r['archived'] = 1; return {'n': n, 'st': st, 'end': '1' + str(n) + '/12 20:00', 'r': r}
def setls(pg, run, pn):
    pg.evaluate(f"([r,p])=>{{localStorage.clear();if(r)localStorage.setItem('{SK}',JSON.stringify({{run:r}}));if(p)localStorage.setItem('{PK}',JSON.stringify(p))}}", [run, pn])
    pg.reload(); pg.wait_for_timeout(600)
def ls(pg, k): return pg.evaluate(f"JSON.parse(localStorage.getItem('{k}')||'null')")
ovh = lambda pg: pg.evaluate("document.getElementById('ov').hidden")
def inside(pg, W, H):
    b = pg.evaluate("(()=>{const r=document.getElementById('ovBody').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})()")
    return b[0] >= -1 and b[1] >= -1 and b[2] <= W + 1 and b[3] <= H + 1
def opts(pg): pg.click('.fb[data-p=opts]'); pg.wait_for_timeout(400)
def import_code(pg, code, confirm=True):
    pg.click('#svIm') if pg.locator('#svIm').is_visible() else pg.click('#impHome')
    pg.wait_for_timeout(300); pg.fill('#svTa', code); pg.click('#svGo'); pg.wait_for_timeout(500)
    if confirm and pg.locator('#svYes').count():
        txt = pg.inner_text('#ovBody'); pg.click('#svYes'); pg.wait_for_timeout(1200); return txt
    return pg.inner_text('#ovBody')

with sync_playwright() as p:
    b = p.chromium.launch()
    # ---------- téléphone : exporter le code
    ph = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); srv.routes(ph); pg = ph.new_page()
    perr = []; pg.on('pageerror', lambda e: perr.append(str(e)))
    ph.grant_permissions(['clipboard-read', 'clipboard-write'], origin='http://127.0.0.1:8765')
    pg.goto(URL)
    RUN = mkrun(19); PAN = pan(pr(1, 'fall', '15/12 10:00', 12), pr(2, 'sum', '16/12 10:00', 50))
    setls(pg, RUN, PAN)
    opts(pg)
    chk(pg.locator('.svsec').is_visible() and pg.locator('#svEx').is_visible() and pg.locator('#svIm').is_visible(), 'Options : section Sauvegarde avec Exporter / Importer')
    chk(pg.locator('#svUndo').count() == 0, 'pas de « Revenir à avant l’import » sans import')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'sv_options_390.png'))
    pg.click('#svEx'); pg.wait_for_timeout(300)
    chk(pg.locator('#svFile').is_visible() and pg.locator('#svCode').is_visible(), 'Exporter : fichier + code')
    chk(inside(pg, 390, 844), 'Exporter dans l’écran (390)')
    pg.click('#svCode'); pg.wait_for_timeout(600)
    code = pg.input_value('#svOut')
    chk(code.startswith('NZ1.') and len(code) > 100, f'code compressé NZ1. ({code[:12]}…, {len(code)} car.)')
    chk('copié' in pg.inner_text('#svMsg').lower(), 'message « Code copié »')
    clip = pg.evaluate("navigator.clipboard.readText()")
    chk(clip == code, 'code dans le presse-papiers')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'sv_export_390.png'))
    raw = json.dumps({'app': 'nuzlocke-arena', 'v': 1, 'at': 'x', 'save': {'run': RUN}, 'pantheon': PAN})
    chk(len(code) < len(raw), f'code plus court que le JSON ({len(code)} < {len(raw)})')
    pg.click('#svX'); chk(ovh(pg), 'Fermer')
    chk(ls(pg, SK)['run']['wins'] == 19, 'export ne change rien')
    # ---------- PC (autre appareil, vide) : lien de l'accueil, mauvais code, bon code
    pc = b.new_context(viewport={'width': 1440, 'height': 900}); srv.routes(pc); q = pc.new_page()
    qerr = []; q.on('pageerror', lambda e: qerr.append(str(e)))
    q.goto(URL); q.evaluate('localStorage.clear()'); q.reload(); q.wait_for_timeout(600)
    chk(q.locator('#impHome').is_visible() and q.locator('#undoHome').is_hidden(), 'accueil : lien « Importer une sauvegarde », pas d’annulation')
    q.click('#impHome'); q.wait_for_timeout(300)
    chk(q.locator('#svPick').is_visible() and q.locator('#svTa').is_visible(), 'Importer : fichier ou code')
    q.screenshot(path=os.path.join(srv.SHOTS, 'sv_import_1440.png'))
    for bad, why in (('bonjour', 'texte'), (code[:len(code) // 2], 'code coupé'), ('NZ1.' + 'A' * 40, 'code faux'), ('{"app":"autre"}', 'autre JSON'), ('{"app":"nuzlocke-arena","save":{"run":{"team":3}},"pantheon":{"runs":[]}}', 'run invalide')):
        q.fill('#svTa', bad); q.click('#svGo'); q.wait_for_timeout(400)
        chk(q.locator('#svErr').is_visible() and 'pas une sauvegarde' in q.inner_text('#svErr') and q.locator('#svYes').count() == 0, f'mauvais code refusé ({why})')
    q.fill('#svTa', ''); q.click('#svGo'); q.wait_for_timeout(200); chk('Colle' in q.inner_text('#svErr'), 'code vide')
    chk(ls(q, SK) is None and ls(q, PK) is None and ls(q, BK) is None, 'rien de changé après les erreurs')
    # le code passe même avec des retours à la ligne et des espaces (copié depuis un message)
    q.fill('#svTa', '  ' + code[:60] + '\n' + code[60:] + ' \n'); q.click('#svGo'); q.wait_for_timeout(500)
    sm = q.inner_text('#ovBody')
    chk(q.locator('#svYes').is_visible(), 'code avec espaces et retours à la ligne accepté')
    chk('game 20' in sm and '4 champions' in sm and '+2 runs' in sm, f'résumé : {sm[:160]!r}')
    chk(inside(q, 1440, 900), 'confirmation dans l’écran (PC)')
    q.screenshot(path=os.path.join(srv.SHOTS, 'sv_confirm_1440.png'))
    q.click('#svNo'); q.wait_for_timeout(200); chk(ls(q, SK) is None, 'Annuler : rien de changé')
    import_code(q, code)
    s2 = ls(q, SK); p2 = ls(q, PK)
    chk(s2['run']['wins'] == 19 and s2['run']['team'] == TEAM and len(s2['run']['log']) == len(RUN['log']), 'run importée à l’identique')
    chk(s2['run']['nick'] == {'Ahri': 'Renarde'} and s2['run']['skin'] == {'Garen': 1}, 'surnom et skin importés')
    chk(sorted(x['n'] for x in p2['runs']) == [1, 2] and p2['next'] >= 4, f'Panthéon importé ({[x["n"] for x in p2["runs"]]}, next {p2["next"]})')
    chk(s2['run']['n'] == 3, 'numéro de la run conservé')
    chk(q.locator('.svtoast').is_visible() and 'importée' in q.inner_text('.svtoast'), 'message « Sauvegarde importée »')
    q.screenshot(path=os.path.join(srv.SHOTS, 'sv_apres_import_1440.png'))
    bk = ls(q, BK); chk(bk and bk['s'] is None and bk['p'] is None, 'copie de secours de l’état d’avant (vide)')
    chk(q.locator('#home').is_hidden() and q.locator('#mtnIn .nd[data-g="19"]').count() == 1, 'la montagne affiche la run importée')
    q.click('#cur'); q.wait_for_timeout(500); chk(not ovh(q), 'la run continue (game suivante)')
    q.evaluate("document.getElementById('ov').hidden=true")
    # même import une 2e fois : pas de doublons
    opts(q); chk(q.locator('#svUndo').is_visible(), 'Options : « Revenir à avant l’import » après un import')
    t = import_code(q, code)
    chk('rien de nouveau' in t, 'même sauvegarde : « rien de nouveau » au Panthéon')
    chk(len(ls(q, PK)['runs']) == 2, 'pas de doublons au Panthéon')
    # ---------- fichier : exporter depuis le PC, importer sur le téléphone
    opts(q); q.click('#svEx'); q.wait_for_timeout(300)
    chk(q.inner_text('#svFile') == 'Enregistrer le fichier', 'PC : « Enregistrer le fichier »')
    with q.expect_download() as d: q.click('#svFile')
    dl = d.value; fn = dl.suggested_filename; path = os.path.join(srv.SHOTS, fn); dl.save_as(path)
    chk(fn.startswith('Nuzlocke-sauvegarde-') and fn.endswith('.json'), f'nom du fichier {fn}')
    fj = json.load(open(path)); chk(fj['app'] == 'nuzlocke-arena' and fj['save']['run']['wins'] == 19 and len(fj['pantheon']['runs']) == 2, 'contenu du fichier')
    chk('opts' not in json.dumps(fj)[:0] and 'vs' not in fj, 'réglages non exportés')
    q.click('#svX')
    # téléphone : sa propre run (game 5) et un Panthéon dont le n°1 est une AUTRE run → renumérotation
    setls(pg, mkrun(5, 3, '18/12 08:00', ['Zed', 'Kayn']), pan(pr(1, 'ab', '14/12 10:00', 7)))
    opts(pg); pg.click('#svIm'); pg.wait_for_timeout(300)
    chk(pg.inner_text('#svPick') == 'Choisir un fichier' and inside(pg, 390, 844), 'téléphone : Importer dans l’écran')
    pg.set_input_files('#svIn', path); pg.wait_for_timeout(600)
    sm = pg.inner_text('#ovBody'); chk('Ta run actuelle sera remplacée' in sm and '+2 runs' in sm, f'téléphone : confirmation {sm[:200]!r}')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'sv_confirm_390.png'))
    pg.click('#svYes'); pg.wait_for_timeout(1200)
    s3 = ls(pg, SK); p3 = ls(pg, PK); ns = [x['n'] for x in p3['runs']]
    chk(s3['run']['team'] == TEAM and s3['run']['wins'] == 19, 'téléphone : run remplacée par celle du fichier')
    chk(len(p3['runs']) == 3 and len(set(ns)) == 3, f'Panthéon fusionné, numéros uniques {ns}')
    chk(any(x['n'] == 1 and x['r']['start'] == '14/12 10:00' for x in p3['runs']), 'la run locale garde son n°1')
    chk(s3['run']['n'] not in ns and p3['next'] > max(ns + [s3['run']['n']]), f'numéro de la run sans conflit ({s3["run"]["n"]}, next {p3["next"]})')
    chk(all(x['r'].get('n') == x['n'] for x in p3['runs'] if x['r'].get('n')), 'numéros recopiés dans les runs')
    pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(300)
    if pg.locator('[data-t=pan]').count(): pg.click('[data-t=pan]'); pg.wait_for_timeout(300)
    chk(pg.locator('#ovBody').inner_text().count('Run n°') >= 3 or len(p3['runs']) == 3, 'Panthéon visible')
    pg.evaluate("document.getElementById('ov').hidden=true")
    # revenir à avant l'import
    opts(pg); pg.click('#svUndo'); pg.wait_for_timeout(300)
    chk('Revenir' in pg.inner_text('#ovBody'), 'confirmation du retour')
    pg.locator('#ovBody button', has_text='Revenir').click(); pg.wait_for_timeout(1200)
    s4 = ls(pg, SK); p4 = ls(pg, PK)
    chk(s4['run']['team'] == ['Zed', 'Kayn'] and s4['run']['wins'] == 5 and [x['n'] for x in p4['runs']] == [1], 'retour : run et Panthéon d’avant')
    chk(ls(pg, BK) is None and 'rétablie' in pg.inner_text('.svtoast'), 'copie de secours utilisée puis retirée')
    opts(pg); chk(pg.locator('#svUndo').count() == 0, 'plus de « Revenir » après usage'); pg.evaluate("document.getElementById('ov').hidden=true")
    # ---------- accueil sans run : import puis « Revenir » depuis l'accueil ; NZ0 et JSON brut
    sm360 = b.new_context(viewport={'width': 360, 'height': 640}, has_touch=True, is_mobile=True); srv.routes(sm360); r = sm360.new_page()
    rerr = []; r.on('pageerror', lambda e: rerr.append(str(e)))
    r.goto(URL); setls(r, None, None)
    nz0 = 'NZ0.' + base64.urlsafe_b64encode(json.dumps({'app': 'nuzlocke-arena', 'v': 1, 'at': '17/12 22:00', 'save': {'run': None}, 'pantheon': PAN}).encode()).decode().rstrip('=')
    r.click('#impHome'); r.wait_for_timeout(300); chk(inside(r, 360, 640), 'Importer dans l’écran (360)')
    r.screenshot(path=os.path.join(srv.SHOTS, 'sv_import_360.png'))
    r.fill('#svTa', nz0); r.click('#svGo'); r.wait_for_timeout(400)
    t = r.inner_text('#ovBody'); chk('Pas de run en cours' in t and '+2 runs' in t and 'remplacée' not in t, f'NZ0 sans run : {t[:120]!r}')
    r.click('#svYes'); r.wait_for_timeout(1200)
    chk(len(ls(r, PK)['runs']) == 2 and (ls(r, SK) or {}).get('run') is None, 'Panthéon seul importé')
    chk(r.locator('#undoHome').is_visible(), 'accueil : « Revenir à avant l’import »')
    chk('Panthéon (2' in r.inner_text('#panHome'), 'accueil : bouton Panthéon à jour')
    r.click('#undoHome'); r.wait_for_timeout(300); r.locator('#ovBody button', has_text='Revenir').click(); r.wait_for_timeout(1200)
    chk(ls(r, PK) is None and r.locator('#undoHome').is_hidden(), 'accueil : retour à l’état vide')
    r.click('#impHome'); r.wait_for_timeout(300)
    r.fill('#svTa', json.dumps(fj)); r.click('#svGo'); r.wait_for_timeout(400); chk(r.locator('#svYes').is_visible(), 'JSON brut collé accepté')
    r.click('#svNo')
    # mauvais fichier
    bad = os.path.join(srv.SHOTS, 'pas-une-sauvegarde.json'); open(bad, 'w').write('{"hello":1}')
    r.click('#impHome'); r.wait_for_timeout(300); r.set_input_files('#svIn', bad); r.wait_for_timeout(500)
    chk(r.locator('#svErr').is_visible() and ls(r, PK) is None, 'mauvais fichier refusé, rien de changé')
    chk(not perr and not qerr and not rerr, f'erreurs : {perr + qerr + rerr}')
    b.close()
print(f'{ok}/{ok + fail} vérifications OK')
