# Fatigue « les 2 flammes » (22/12) et délaissement : règles (modèle indépendant sur des games au hasard), affichage, anciennes sauvegardes, cas limites, 360 et 390 px.
import os, json, srv
from playwright.sync_api import sync_playwright
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
T5 = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
BLD = {'Ahri': 'AP', 'Garen': 'Bruiser', 'Jinx': 'Tireur', 'Lux': 'AP', 'Thresh': 'Support', 'Zed': 'Létalité', 'Annie': 'AP'}
def mk(team, g, **kw):
    log = [{'c': team[i % len(team)], 'r': 'V', 't': 'x', 'h': g - i} for i in range(g)]
    r = {'f2': 1, 'start': 'x', 'team': team, 'dead': [], 'active': team[0], 'wins': g, 'losses': 0, 'caps': g // 3, 'camps': [x for x in (10, 20, 30, 40) if x <= g],
         'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': dict(BLD)}
    r.update(kw); return r
def st(pg): return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
def put(pg, r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(600)
def popups(pg, seen):
    for _ in range(14):
        pg.wait_for_timeout(420)
        if pg.is_hidden('#ov'): return
        if pg.locator('#cpOk').count():
            r = st(pg); offer = r.get('offer') or []
            seen.append(('offer', offer)); pg.locator('.cw').nth(0).click(); pg.click('#cpOk'); continue
        if pg.locator('.camp').count(): seen.append('camp'); pg.click('#campGo'); continue
        t = pg.inner_text('#ovBody')
        if 'Nouveau run' in t: return
        if 'a quitté la cordée' in t: seen.append('depart:' + t.split('a quitté')[0].strip().split('\n')[-1].strip()); pg.click('button:has-text("Compris")'); continue
        for l in ['Continuer', 'Oui, défaite']:
            if pg.locator(f'button:has-text("{l}")').count(): pg.click(f'button:has-text("{l}")'); break
def play(pg, c, res='W'):
    seen = []
    pg.click('#cur'); pg.wait_for_timeout(250)
    if pg.locator(f'.pk[data-c="{c}"]').count(): pg.click(f'.pk[data-c="{c}"]', force=True)
    pg.click({'W': '#gW', 'T': '#gT', 'L': '#gL'}[res]); popups(pg, seen); return seen
def inter(a, b): return a and b and not (a['x'] + a['width'] <= b['x'] or b['x'] + b['width'] <= a['x'] or a['y'] + a['height'] <= b['y'] or b['y'] + b['height'] <= a['y'])
def inside(a, b): return a and b and a['x'] >= b['x'] - .5 and a['y'] >= b['y'] - .5 and a['x'] + a['width'] <= b['x'] + b['width'] + .5 and a['y'] + a['height'] <= b['y'] + b['height'] + .5
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((390, 844), (360, 640)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=2, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(4000)
        pg.goto(URL); pg.wait_for_timeout(300)
        # ---------- 1. ancienne sauvegarde : flammes rejouées d'après l'historique, personne de surmené ----------
        r = mk(list(T5), 15, fz={'Garen': 5, 'Ahri': 3}, ko={'Garen': 1}); del r['f2']; put(pg, r); r = st(pg)
        chk(r['f2'] == 1 and r['fz'] == {'Ahri': 1, 'Garen': 1} and not any(r['ko'].values()), f'{W} ancienne sauvegarde convertie {r["fz"]} {r["ko"]}')
        a0 = r; pg.reload(); pg.wait_for_timeout(400); chk(st(pg)['fz'] == a0['fz'], f'{W} convertie une seule fois')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(400); chk(pg.locator('.cw .hp').count() == 5 and pg.locator('.cw .hp .fl1').count() == 2 and pg.locator('.cw .hp .fl0').count() == 3 and pg.locator('.cw .hp .fim').count() == 5 and pg.locator('.kot').count() == 0, f'{W} 2 flammes sur chaque carte')
        pg.locator('.cw[data-c=Jinx]').click(); pg.wait_for_timeout(400); chk('reposé' in pg.inner_text('#fFz') and pg.locator('.fzrow.z .flm[data-n="0"]').count() == 1, f'{W} fiche : reposé, 2 flammes éteintes'); pg.click('#fClose')
        # ---------- 2. montée, avertissement, surmenage, retour ----------
        put(pg, mk(list(T5), 15)); w = lambda: pg.locator('#fWarn').inner_text()
        for k in (1, 2):
            play(pg, 'Ahri'); r = st(pg); chk(r['fz'] == {'Ahri': k} and not r['ko'].get('Ahri'), f'{W} {k} flamme(s) {r["fz"]}'); chk(all(r['idle'].get(x) == k for x in T5 if x != 'Ahri') and r['idle']['Ahri'] == 0, f'{W} idle')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(400); chk(pg.locator('.cw.hot[data-c=Ahri] .hp .fl2').count() == 1 and 'fatigue 2 sur 2' in pg.get_attribute('.cw[data-c=Ahri]', 'aria-label'), f'{W} carte : 2 flammes')
        hp = pg.locator('.cw[data-c=Ahri] .hp').bounding_box(); bp = pg.locator('.cw[data-c=Ahri] .bp').bounding_box(); cd = pg.locator('.cw[data-c=Ahri] .cd').bounding_box(); chk(inside(hp, cd) and not inter(hp, bp), f'{W} flammes dans la carte, sans chevaucher le build')
        pg.locator('.cw[data-c=Ahri]').click(); pg.wait_for_timeout(300); chk('après 2 parties' in pg.inner_text('#fFz'), f'{W} fiche : s’éteignent après 2 autres'); pg.click('#fClose')
        pg.click('#cur'); pg.wait_for_timeout(250); pg.click('.pk[data-c=Ahri]'); chk('Encore une game avec Ahri' in w() and 'elle sera surmenée' in w(), f'{W} avertissement'); pg.screenshot(path=f'{srv.SHOTS}/f_avert_{W}.png'); pg.click('.pk[data-c=Garen]'); chk(w() == '' and not pg.is_visible('#fWarn'), f'{W} pas d’avertissement pour Garen'); chk(pg.locator('.pk .flm').count() == 5 and pg.evaluate('document.documentElement.scrollWidth') <= W, f'{W} flammes au choix, sans débordement'); pg.evaluate('close()'); pg.wait_for_timeout(200)
        play(pg, 'Ahri'); r = st(pg); chk(r['ko'].get('Ahri') == 1 and r['fz']['Ahri'] == 2 and r['sur'] == {'Ahri': 1} and len(r['reserve']) == 1, f'{W} 3e game : surmenée, capture 18 au camp')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(400); chk(pg.locator('.cw.ko[data-c=Ahri] .kt').inner_text().upper() == 'SURMENÉE' and 'après 2 parties' in pg.inner_text('.cw[data-c=Ahri] .kr') and pg.locator('.cw[data-c=Ahri] .hp').count() == 0 and pg.locator('.cw[data-c=Ahri] .flm.fl3 .fim').count() == 1, f'{W} carte surmenée'); pg.screenshot(path=f'{srv.SHOTS}/f_equipe_surmene_{W}.png')
        pg.locator('.cw[data-c=Ahri]').click(); pg.wait_for_timeout(400); chk('Surmenée' in pg.inner_text('#fFz') and 'revient après 2 parties' in pg.inner_text('#fFz') and pg.locator('.fcard.ko .kov').count() == 1, f'{W} fiche surmenée'); pg.click('#fClose')
        pg.click('#cur'); pg.wait_for_timeout(250); chk(pg.locator('.pk.ko[data-c=Ahri] .pr').inner_text() == 'après 2 parties' and st(pg)['active'] != 'Ahri', f'{W} médaillon'); pg.click('.pk[data-c=Ahri]', force=True); pg.wait_for_timeout(100); chk(pg.get_attribute('.pk[data-c=Ahri]', 'aria-pressed') == 'false', f'{W} non sélectionnable')
        chk(pg.locator('.allko').count() == 0, f'{W} pas de message « toute la cordée »'); pg.screenshot(path=f'{srv.SHOTS}/f_choix_surmene_{W}.png'); pg.evaluate('close()'); pg.wait_for_timeout(200)
        play(pg, 'Garen'); play(pg, 'Garen'); r = st(pg); chk(r['ko'].get('Ahri') and r['ot']['Ahri'] == ['Garen'] and r['idle']['Ahri'] == 0, f'{W} 2 fois le même : ne compte qu’une fois, délaissement gelé')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); chk('après 1 partie' in pg.inner_text('.cw[data-c=Ahri] .kr') and 'parties' not in pg.inner_text('.cw[data-c=Ahri] .kr'), f'{W} après 1 partie (singulier)'); pg.click('.thead .close')
        play(pg, 'Jinx'); r = st(pg); chk('Ahri' not in r['fz'] and not r['ko'].get('Ahri') and r['fz'] == {'Garen': 2, 'Jinx': 1}, f'{W} Ahri revient reposée {r["fz"]}')
        # à 3 puis 2 en vie ; un champion qui meurt compte comme « a joué »
        put(pg, mk(['Ahri', 'Garen', 'Jinx'], 12, capMiss=99)); play(pg, 'Ahri'); play(pg, 'Garen', 'L'); r = st(pg); chk(r['team'] == ['Ahri', 'Jinx'] and not r['fz'], f'{W} plus que 2 : 1 seul autre suffit {r["fz"]}')
        for c in ('Ahri', 'Jinx', 'Ahri', 'Jinx'): play(pg, c)
        chk(not st(pg)['ko'].get('Ahri') and st(pg)['fz'] == {'Jinx': 1}, f'{W} à 2 en alternance : jamais surmené')
        # modèle indépendant sur des games au hasard
        import random
        for n in (2, 3, 5):
            rnd = random.Random(n * W); team = T5[:n]; put(pg, mk(list(team), 0, capMiss=99, camps=[10, 20, 30, 40])); F = {c: 0 for c in team}; K = set(); O = {c: set() for c in team}
            for g in range(16):
                pool = [c for c in team if c not in K]; c = rnd.choice(pool[:2] if rnd.random() < .6 else pool)
                pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('nuzlocke-arena-v2'));s.run.idle={};localStorage.setItem('nuzlocke-arena-v2',JSON.stringify(s))}"); pg.reload(); pg.wait_for_timeout(250); play(pg, c)
                if F[c] == 2: K.add(c)
                F[c] = min(2, F[c] + 1); O[c] = set()
                for x in team:
                    if x != c and F[x]:
                        O[x].add(c)
                        if len(O[x]) >= (2 if n > 2 else 1): F[x] = 0; O[x] = set(); K.discard(x)
                r = st(pg); chk({c: v for c, v in F.items() if v} == {c: v for c, v in r['fz'].items() if v} and K == {c for c in r['ko'] if r['ko'][c]}, f'{W} modèle {n} game {g + 1} {c} : {F} {K} / {r["fz"]} {r["ko"]}')
        # état de départ de la partie délaissement
        put(pg, mk(list(T5), 23, fz={'Garen': 1}, ot={'Garen': []}, idle={'Jinx': 8, 'Lux': 8, 'Thresh': 8, 'Ahri': 1, 'Garen': 0}))
        # ---------- 3. délaissement ----------
        chk(pg.inner_text('.fbad') == '3' and pg.get_attribute('.fb[data-p=team]', 'aria-label') == 'Équipe, 3 délaissés', f'{W} pastille 3')
        pg.screenshot(path=f'{srv.SHOTS}/f_sentier_{W}.png')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(400)
        for c in ['Jinx', 'Lux', 'Thresh']:
            chk(pg.locator(f'.cw[data-c={c}] .dl').inner_text().upper() in ('DÉLAISSÉ', 'DÉLAISSÉE') and pg.locator(f'.cw[data-c={c}] .dt .sg').count() == 2, f'{W} {c} délaissé 2 points')
            dl = pg.locator(f'.cw[data-c={c}] .dl').bounding_box(); dc = pg.locator(f'.cw[data-c={c}] .dlc').bounding_box(); nt = pg.locator(f'.cw[data-c={c}] .nt').bounding_box(); cd = pg.locator(f'.cw[data-c={c}] .cd').bounding_box()
            chk(inside(dl, cd) and inside(dc, cd) and not inter(dl, nt) and not inter(dc, nt) and dl['x'] - cd['x'] < 30 and dl['y'] - cd['y'] < 30, f'{W} {c} étiquette en haut à gauche, sans chevaucher le nom')
            chk(', part dans 2 games' in pg.get_attribute(f'.cw[data-c={c}]', 'aria-label') and 'délaissé' in pg.get_attribute(f'.cw[data-c={c}]', 'aria-label'), f'{W} aria délaissé')
        chk(pg.locator('.cw[data-c=Garen] .dl').count() == 0 and pg.locator('.cw[data-c=Ahri] .dl').count() == 0, f'{W} pas d\'étiquette sur les joués')
        chk(pg.evaluate('document.documentElement.scrollWidth') <= W, f'{W} pas de débordement Équipe')
        pg.screenshot(path=f'{srv.SHOTS}/f_equipe_delaisses_{W}.png')
        pg.locator('.cw[data-c=Jinx]').click(); pg.wait_for_timeout(400)
        chk('part dans 2 games' in pg.inner_text('#fDl').lower() and pg.locator('.fpic .dl').count() == 1, f'{W} fiche délaissé')
        pg.click('#fClose')
        pg.click('#cur'); pg.wait_for_timeout(250)
        chk(pg.locator('.pk.sulk .dl').count() == 3 and pg.locator('.pk[data-c=Jinx] .pd').inner_text() == 'part dans 2', f'{W} choix : mini-étiquettes')
        for c in ['Jinx', 'Lux', 'Thresh']:
            chk(inside(pg.locator(f'.pk[data-c={c}] .dl').bounding_box(), pg.locator('#ovBody').bounding_box()), f'{W} mini-étiquette {c} dans la fenêtre')
        pg.screenshot(path=f'{srv.SHOTS}/f_choix_delaisses_{W}.png')
        pg.evaluate('close()'); pg.wait_for_timeout(200)
        wl = [l for l in st(pg)['log'] if l['c'] == 'Lux' and l['r'] == 'V']
        play(pg, 'Lux')  # 24, retrouvailles + capture
        r = st(pg); e = [l for l in r['log'] if l['r'] == 'V'][0]
        chk(e['c'] == 'Lux' and e.get('sulk') == 1, f'{W} retrouvailles marquées')
        chk(r['idle']['Lux'] == 0 and r['idle']['Jinx'] == 9, f'{W} Lux revient, Jinx 9')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300)
        chk(pg.locator('.cw[data-c=Jinx] .dt .sg').count() == 1 and pg.locator('.cw[data-c=Lux] .dl').count() == 0, f'{W} 1 point, Lux plus délaissée')
        pg.locator('.cw[data-c=Lux]').click(); pg.wait_for_timeout(400)
        chk(pg.inner_text('#fW') == str(len(wl) + 1), f'{W} fiche : Victoires compte toutes les victoires')
        pg.click('#fClose')
        pg.click('#cur'); pg.wait_for_timeout(250); chk(pg.locator('.pk[data-c=Jinx] .pd').inner_text() == 'part dans 1', f'{W} part dans 1'); pg.evaluate('close()'); pg.wait_for_timeout(200)
        seen = play(pg, 'Garen')  # 25 -> Jinx et Thresh partent
        dep = [x for x in seen if isinstance(x, str) and x.startswith('depart')]
        chk(sorted(dep) == ['depart:Jinx', 'depart:Thresh'], f'{W} deux messages de départ : {seen}')
        r = st(pg)
        chk(r['team'] == ['Ahri', 'Garen', 'Lux'] or sorted(r['team']) == ['Ahri', 'Garen', 'Lux'], f'{W} équipe après départs {r["team"]}')
        chk(sorted(d['c'] for d in r['left']) == ['Jinx', 'Thresh'] and all(d['h'] == 25 for d in r['left']), f'{W} partis à la game 25')
        chk(sorted(l['c'] for l in r['log'] if l['r'] == 'P') == ['Jinx', 'Thresh'] and 'gone' not in r, f'{W} journal P, rien en attente')
        chk(all(x not in r.get('fz', {}) and x not in r.get('idle', {}) for x in ['Jinx', 'Thresh']), f'{W} compteurs des partis effacés')
        chk(pg.locator('.fbad').count() == 0, f'{W} plus de pastille')
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(200)
        chk(pg.locator('.log li:has-text("Parti")').count() == 2, f'{W} carnet : 2 lignes « Parti »')
        pg.click('[data-t=grave]'); pg.wait_for_timeout(200)
        chk('Cimetière (2)' in pg.inner_text('[data-t=grave]') and pg.locator('.tomb.gone').count() == 2 and pg.inner_text('.gsec') == 'Partis' and 'Parti à la game 25' in pg.inner_text('#jBody'), f'{W} cimetière section Partis')
        pg.screenshot(path=f'{srv.SHOTS}/f_journal_{W}.png'); pg.click('.sheet .close')
        # capture : partis exclus (plusieurs tirages)
        bad = 0; n = 0
        for i in range(25):
            r = st(pg); r2 = dict(r); r2['offer'] = None; r2.pop('offer', None); r2.pop('offerB', None); r2['caps'] = r2['caps'] - 1
            put(pg, r2)
            if pg.locator('#cpOk').count():
                o = st(pg).get('offer') or pg.evaluate("[...document.querySelectorAll('.cw')].map(b=>b.dataset.c)"); n += 1
                bad += sum(1 for c in o if c in ('Jinx', 'Thresh'))
        chk(n >= 20 and bad == 0, f'{W} partis jamais proposés en capture ({n} tirages, {bad})')
        # ---------- 4. message de départ : rechargement ----------
        put(pg, mk(['Ahri', 'Garen', 'Lux'], 25, idle={'Lux': 9}, fz={}, ko={}, nick={'Lux': '<img src=x onerror=alert(1)>'}))
        pg.click('#cur'); pg.wait_for_timeout(250); pg.click('.pk[data-c=Garen]'); pg.click('#gW'); pg.wait_for_timeout(900)
        chk('a quitté la cordée' in pg.inner_text('#ovBody') and '<img src=x' in pg.inner_text('#ovBody'), f'{W} message, surnom affiché tel quel')
        chk(pg.locator('#ovBody :is(.letter,.lt,h2) img').count() == 0, f'{W} pas d\'injection')
        chk(pg.locator('.box.gone .med,.plq.sad .ci').count() == 1, f'{W} médaillon gris')
        pg.screenshot(path=f'{srv.SHOTS}/f_depart_{W}.png')
        chk(st(pg)['gone'] == ['Lux'], f'{W} départ en attente sauvegardé')
        pg.reload(); pg.wait_for_timeout(900)
        chk('a quitté la cordée' in pg.inner_text('#ovBody'), f'{W} message rejoué après rechargement')
        pg.click('button:has-text("Compris")'); pg.wait_for_timeout(500)
        chk('gone' not in st(pg) and pg.is_hidden('#ov'), f'{W} message fermé')
        pg.reload(); pg.wait_for_timeout(700); chk(pg.is_hidden('#ov'), f'{W} pas rejoué une 2e fois')
        # départ + capture la même game : départ d'abord, puis la capture rejoint l'équipe (place libérée)
        put(pg, mk(T5, 29, idle={'Jinx': 9}))
        seen = play(pg, 'Ahri')
        kinds = [x if isinstance(x, str) else x[0] for x in seen]
        chk(kinds[:2] == ['depart:Jinx', 'offer'], f'{W} départ puis capture : {kinds}')
        r = st(pg); chk(len(r['team']) == 5 and not r['reserve'], f'{W} recrue dans l\'équipe (place libérée)')
        chk(all(r.get('fz', {}).get(c, 0) == 0 and r.get('idle', {}).get(c, 0) == 0 for c in r['team'] if c not in T5), f'{W} recrue à 0')
        # départ qui vide l'équipe après une défaite : run perdu
        put(pg, mk(['Ahri', 'Jinx'], 13, idle={'Jinx': 9}, caps=4))
        seen = play(pg, 'Ahri', 'L')
        chk('depart:Jinx' in seen and 'Chute en montagne' in pg.inner_text('#ovBody'), f'{W} départ puis run perdu {seen}')
        # ---------- 5. cas limites ----------
        # solo : rien ne compte, rien ne s'affiche
        put(pg, mk(['Annie'], 3, caps=1))
        for _ in range(2): play(pg, 'Annie')
        r = st(pg); chk(not r.get('fz') and not r.get('idle'), f'{W} starter seul : pas de fatigue {r.get("fz")}')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); chk(pg.locator('.hp, .kot, .dl').count() == 0, f'{W} solo : rien sur la carte')
        pg.locator('.tlist .cw').first.click(); pg.wait_for_timeout(300); chk(pg.locator('#fFz').count() == 0, f'{W} solo : pas de ligne Fatigue'); pg.click('#fClose')
        # dernier survivant épuisé : redevient jouable, rien d'affiché
        put(pg, mk(['Ahri'], 21, fz={'Ahri': 2}, ko={'Ahri': 1}, caps=7))
        pg.click('#cur'); pg.wait_for_timeout(250); chk(pg.locator('#gW').count() == 1 and pg.locator('.allko').count() == 0, f'{W} survivant seul jouable'); pg.evaluate('close()'); pg.wait_for_timeout(200)
        # toute la cordée épuisée
        put(pg, mk(['Ahri', 'Garen'], 22, fz={'Ahri': 2, 'Garen': 2}, ot={'Ahri': [], 'Garen': []}, ko={'Ahri': 1, 'Garen': 1}, caps=7))
        pg.click('#cur'); pg.wait_for_timeout(250)
        chk(pg.locator('.allko').count() == 1 and pg.locator('.pk.ko').count() == 0, f'{W} toute la cordée épuisée : message, médaillons jouables')
        pg.screenshot(path=f'{srv.SHOTS}/f_tous_epuises_{W}.png')
        pg.click('.pk[data-c=Garen]'); chk(pg.get_attribute('.pk[data-c=Garen]', 'aria-pressed') == 'true', f'{W} Garen sélectionnable')
        pg.click('#gW'); popups(pg, []); r = st(pg)
        chk(r['fz'] == {'Garen': 2} and r['ko'] == {'Garen': 1}, f'{W} après : {r["fz"]} {r["ko"]}')
        chk(r['idle'].get('Ahri', 0) == 0, f'{W} gelé même quand tous épuisés')
        # échange au camp : compteurs à 0 dans les deux sens
        put(pg, mk(list(T5), 30, camps=[10, 20], reserve=['Zed'], fz={'Jinx': 2, 'Ahri': 2}, idle={'Jinx': 3, 'Lux': 9}, ko={}))
        try: pg.wait_for_selector('.camp', timeout=3000)  # le jeu ouvre le camp 300 + 350 ms après le chargement
        except Exception: pass
        chk(pg.locator('.camp').count() == 1, f'{W} camp ouvert')
        pg.click('.cm[data-z=r]'); pg.click('.cm[data-z=t][data-i="2"]'); pg.wait_for_timeout(200)
        r = st(pg); chk(r['team'][2] == 'Zed' and r['reserve'] == ['Jinx'], f'{W} échange fait')
        chk('Jinx' not in r['fz'] and 'Jinx' not in r['idle'] and 'Zed' not in r['fz'] and r['fz']['Ahri'] == 2 and r['idle']['Lux'] == 9, f'{W} compteurs remis à 0 (Jinx, Zed), autres gardés')
        pg.click('.cm[data-z=r]'); pg.click('.cm[data-z=t][data-i="2"]'); pg.wait_for_timeout(200)
        r = st(pg); chk(r['team'][2] == 'Jinx' and 'Jinx' not in r['fz'], f'{W} Jinx revient à 0')
        pg.click('#campGo'); pg.wait_for_timeout(300)
        seen = play(pg, 'Ahri'); r = st(pg)
        chk(any(str(x) == 'depart:Lux' for x in seen) and 'Zed' not in r['idle'], f'{W} réserve non concernée, Lux part {seen}')
        # mort : compteurs effacés
        put(pg, mk(list(T5), 31, camps=[10, 20, 30], fz={'Jinx': 1}, idle={'Jinx': 0, 'Lux': 2}))
        play(pg, 'Jinx', 'L'); r = st(pg)
        chk('Jinx' not in r['team'] and 'Jinx' not in r['fz'] and 'Jinx' not in r['idle'] and r['idle']['Lux'] == 3, f'{W} mort : compteurs effacés {r["fz"]} {r["idle"]}')
        # retrouvailles qui comptent pas pour les paliers : 1 victoire + retrouvailles = rang Aguerri (2) pas atteint
        lg = [{'c': 'Lux', 'r': 'V', 't': 'x', 'h': 31}] + [{'c': 'Ahri', 'r': 'V', 't': 'x', 'h': 30 - i} for i in range(30)]
        put(pg, mk(['Ahri', 'Lux'], 31, log=lg, camps=[10, 20, 30], idle={'Lux': 8}, caps=10))
        play(pg, 'Lux'); pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); pg.locator('.cw[data-c=Lux]').click(); pg.wait_for_timeout(300)
        chk(pg.inner_text('#fW') == '2', f'{W} 2 victoires affichées')
        pg.click('.frow[data-k=build]'); pg.wait_for_timeout(200)
        chk(pg.locator('.bscr').count() == 0, f'{W} rang Aguerri pas débloqué par la game des retrouvailles')
        pg.click('#fClose') if pg.locator('#fClose').count() else None
        chk(not errs, f'{W} erreurs JS {errs[:3]}')
        ctx.close()
    b.close()
print(f't_fatigue : {ok}/{ok + fail}')
raise SystemExit(1 if fail else 0)
