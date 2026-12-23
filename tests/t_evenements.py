# Événements (validés le 16/12/2026) : symboles du sentier, réserve de bonus (pastilles, double, négatif),
# pacte (bonus contre un prix, poids, cohérence, chaque prix payé, réserve pleine), défis (facile/difficile, contrainte, réussite/échec, inapplicable, refus),
# surprises (tirage une fois sur deux, mentor, brouillard, voyageur), effets des bonus (bouclier, grâce, large choix,
# stratège, étendard, réconciliation), journal / fiche de game, rechargement, anciennes sauvegardes, 360/390 px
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
SK = 'nuzlocke-arena-v2'
st = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
def mk(g, team=('Ahri', 'Garen', 'Jinx'), **kw):
    log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)], 'r': 'V', 't': '16/12 18:%02d' % (i % 60), 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': team[(i // 3) % len(team)], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    r = {'f2': 1, 'n': 3, 'start': '16/12 18:00', 'team': list(team), 'dead': [], 'active': team[0], 'wins': g, 'losses': 0,
         'caps': g // 3, 'log': log, 'build': {c: 'AP' for c in team}, 'rerolls': 0, 'top1': 0}
    r.update(kw); return r
def put(pg, r):
    pg.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", r); pg.reload(); pg.wait_for_timeout(450)
def cur(pg): pg.click('#cur'); pg.wait_for_timeout(350)
def res(pg, k):
    pg.click({'top': '#gT', 'V': '#gW', 'D': '#gL'}[k]); pg.wait_for_timeout(350)
    if k == 'D': pg.click('#ovBody button.defeat'); pg.wait_for_timeout(450)
def bon(pg, k):
    r = st(pg); return (r.get('rerolls') or 0) if k == 'relance' else ((r.get('bon') or {}).get(k) or 0)
def box_in(pg, W, H, sel='#ovBody'):
    b = pg.locator(sel).bounding_box(); return b and b['x'] >= -1 and b['x'] + b['width'] <= W + 1 and b['y'] >= -1 and b['y'] + b['height'] <= H + 1
def ovclose(pg):
    pg.evaluate("document.getElementById('ov').hidden=true"); pg.wait_for_timeout(100)

with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((390, 844), (360, 640)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx, ev=True)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(URL); pg.wait_for_timeout(300)
        P = f'{W} :'

        # 1. symboles du sentier : V2 (depuis le 18/12) = seules la game en cours et les 2 suivantes sont montrées ;
        #    on parcourt le sentier de 2 en 2 pour retrouver tout le calendrier, et on vérifie que rien n'apparaît au-delà
        acc = {'pact': set(), 'defi': set(), 'surp': set()}; beyond = []
        for gg in range(48, -1, -2):
            put(pg, mk(gg))
            for k in acc:
                xs = [int(x) for x in pg.eval_on_selector_all(f'#mtnIn .evm.{k}:not(.evbig)', 'e=>e.map(x=>x.dataset.g)')]
                acc[k] |= set(xs); beyond += [x for x in xs if x > gg + 3]
        g = lambda k: sorted(acc[k])
        chk(not beyond, f'{P} aucun symbole au-delà des 2 games suivantes {beyond[:4]}')
        chk(g('pact') == [i for i in range(2, 50) if i % 3 == 2 and (i // 3) % 2 == 0] and g('pact')[:3] == [2, 8, 14], f'{P} pactes {g("pact")[:5]}')
        chk(g('defi')[:3] == [5, 11, 17] and all(i % 6 == 5 for i in g('defi')), f'{P} défis {g("defi")[:5]}')
        chk(g('surp')[:3] == [4, 7, 10] and 1 not in g('surp') and all(i % 3 == 1 for i in g('surp')), f'{P} surprises {g("surp")[:5]}')
        chk(pg.locator('#mtnIn .evm.evbig').count() == 0, f'{P} game 1 : aucun événement')
        chk(pg.locator('#mtnIn .evm[data-g="3"],#mtnIn .evm[data-g="6"]').count() == 0, f'{P} rien sur les rounds de capture')
        chk(pg.locator('#bres').is_hidden(), f'{P} réserve vide cachée')
        # icônes centrées dans leur cercle (bug du 16/12 : « .mtn svg » les envoyait en haut à gauche)
        cen = pg.evaluate("""()=>[...document.querySelectorAll('#mtnIn .evm svg')].slice(0,12).map(s=>{const a=s.getBoundingClientRect(),b=s.parentElement.getBoundingClientRect();return Math.max(Math.abs(a.x+a.width/2-b.x-b.width/2),Math.abs(a.y+a.height/2-b.y-b.height/2))})""")
        chk(cen and max(cen) < 0.6, f'{P} icônes du sentier centrées {cen[:4]}')
        cur(pg); chk(pg.locator('#gW').count() == 1 and pg.locator('.band').count() == 0, f'{P} game 1 normale'); res(pg, 'V')
        chk(pg.locator('#mtnIn .evm.evbig.pact').count() == 1, f'{P} gros médaillon du pacte à côté de la game 2')
        cb, eb = pg.locator('#cur').bounding_box(), pg.locator('#mtnIn .evm.evbig').bounding_box()
        chk(abs(eb['width'] - 30) < 1 and eb['x'] > cb['x'] + cb['width'] / 2 and eb['y'] < cb['y'] + cb['height'] / 2, f'{P} gros médaillon 30 px en haut à droite')
        sb = pg.locator('#mtnIn .evm.surp').first.bounding_box(); chk(abs(sb['width'] - 24) < 1, f'{P} symbole 24 px')

        # 2. pacte
        cur(pg)
        chk(pg.locator('.pof').count() == 3 and pg.locator('#pOk').is_disabled(), f'{P} 3 pactes, Sceller grisé')
        t = pg.inner_text('#ovBody').upper(); chk('PACTE · GAME 2' in t and 'SCELLE UN PACTE' in t and t.count('PRIX ·') == 3, f'{P} titres du pacte')
        chk(box_in(pg, W, H), f'{P} pacte dans l\'écran')
        o1 = pg.eval_on_selector_all('.pof', 'e=>e.map(x=>x.dataset.k+":"+x.dataset.p)')
        chk(len({x.split(':')[0] for x in o1}) == 3, f'{P} bonus distincts {o1}')
        pg.mouse.click(3, 3); pg.wait_for_timeout(150); chk(pg.is_visible('#ov') and pg.locator('.pof').count() == 3, f'{P} pacte non fermable à côté')
        pg.reload(); pg.wait_for_timeout(450); cur(pg)
        chk(pg.eval_on_selector_all('.pof', 'e=>e.map(x=>x.dataset.k+":"+x.dataset.p)') == o1, f'{P} mêmes pactes après rechargement')
        pg.click('#pNo'); pg.wait_for_timeout(400)
        chk(pg.locator('#gW').count() == 1 and not st(pg).get('bon') and (st(pg).get('rerolls') or 0) == 0 and not st(pg).get('ko'), f'{P} refuser : gratuit')
        ovclose(pg)
        # tirages : cohérence (jamais Relance/Dette ni Large choix/Capture maigre), poids (bonus fort = prix lourd), applicabilité
        FORT = {'bouclier', 'grace', 'choix'}; LOURD = {'epuis', 'maigre'}; bad = []; poids = 0; nb = 0
        for tr in range(14):
            put(pg, mk(1, team=('Ahri', 'Garen', 'Jinx') if tr % 2 else ('Ahri',))); cur(pg)
            for x in pg.eval_on_selector_all('.pof', 'e=>e.map(x=>[x.dataset.k,x.dataset.p])'):
                nb += 1
                if (x[0], x[1]) in (('relance', 'dette'), ('choix', 'maigre')): bad.append(x)
                if tr % 2 == 0 and x[1] in ('epuis', 'fatigue', 'impose'): bad.append(('solo',) + tuple(x))
                if tr % 2 and ((x[0] in FORT) != (x[1] in LOURD)): poids += 1
            ovclose(pg)
        chk(not bad, f'{P} pactes incohérents {bad[:3]}'); chk(poids == 0, f'{P} poids des prix ({poids} sur {nb})')
        # chaque prix payé tout de suite
        def pact_with(pp, team=('Ahri', 'Garen', 'Jinx'), **kw):
            for tr in range(60):
                put(pg, mk(1, team=team, **kw)); cur(pg)
                L = pg.eval_on_selector_all('.pof', 'e=>e.map(x=>x.dataset.p)')
                if pp in L: return L.index(pp)
                ovclose(pg)
            return None
        i = pact_with('epuis')
        chk(i is not None, f'{P} prix Épuisement trouvé')
        if i is not None:
            k = pg.locator('.pof').nth(i).get_attribute('data-k'); tgt = st(pg)['ev']['o'][i]['c']
            chk(tgt in pg.locator('.pof').nth(i).inner_text(), f'{P} nom du champion épuisé affiché')
            pg.locator('.pof').nth(i).click(); pg.click('#pOk'); pg.wait_for_timeout(500); r = st(pg)
            chk(not (r.get('ko') or {}).get(tgt) and r['fz'].get(tgt) == 2 and bon(pg, k) == 1, f'{P} épuisement payé')
            chk(pg.locator(f'.pk[data-c={tgt}] .flm.fl2').count() == 1 and pg.locator('.pk.ko').count() == 0 and 'Pacte scellé' in pg.inner_text('.band.bandP'), f'{P} 2 flammes, jouable + bandeau du pacte')
            res(pg, 'V'); chk(st(pg)['log'][0].get('pa', {}).get('p') == 'epuis', f'{P} pacte noté dans la game')
            ovclose(pg); pg.click('#mtnIn .nd[data-g="2"]'); pg.wait_for_timeout(200); chk('Pacte' in pg.inner_text('#ovBody'), f'{P} fiche de la game : pacte'); ovclose(pg)
        i = pact_with('dette')
        if i is not None:
            pg.locator('.pof').nth(i).click(); pg.click('#pOk'); pg.wait_for_timeout(500)
            chk(bon(pg, 'relance') == -1 and pg.locator('#bres .bk.neg[data-k=relance]').count() == 1, f'{P} dette : relance à −1'); ovclose(pg)
        else: chk(False, f'{P} prix Dette trouvé')
        i = pact_with('fatigue', fz={'Garen': 1})
        if i is not None:
            pg.locator('.pof').nth(i).click(); pg.click('#pOk'); pg.wait_for_timeout(500); r = st(pg)
            chk(r['fz'] == {'Ahri': 1, 'Garen': 2, 'Jinx': 1} and not (r.get('ko') or {}).get('Garen'), f'{P} +1 flamme pour la cordée {r.get("fz")}'); ovclose(pg)
        else: chk(False, f'{P} prix Fatigue trouvé')
        i = pact_with('impose')
        if i is not None:
            tgt = st(pg)['ev']['o'][i]['c']; pg.locator('.pof').nth(i).click(); pg.click('#pOk'); pg.wait_for_timeout(500)
            chk(pg.locator(f'.pk.lockd[data-c={tgt}]').count() == 1 and pg.locator('.pk.fog').count() == 2, f'{P} champion imposé {tgt}')
            res(pg, 'V'); chk(st(pg)['log'][0]['c'] == tgt, f'{P} game jouée avec le champion imposé')
        else: chk(False, f'{P} prix Champion imposé trouvé')
        ovclose(pg)
        i = pact_with('maigre')
        if i is not None:
            k = pg.locator('.pof').nth(i).get_attribute('data-k'); pg.locator('.pof').nth(i).click(); pg.click('#pOk'); pg.wait_for_timeout(500)
            chk(st(pg).get('maigre') == 1 and bon(pg, k) == 1, f'{P} capture maigre notée')
            res(pg, 'V'); cur(pg); res(pg, 'V'); pg.wait_for_timeout(500)
            n_ = pg.locator('.cw').count(); chk(n_ == 2 and 'Capture maigre' in pg.inner_text('#ovBody'), f'{P} capture maigre : {n_} champions')
            r2 = st(pg); r2['rerolls'] = 1; put(pg, r2); pg.wait_for_timeout(300); pg.click('#cpRe'); pg.wait_for_timeout(300)
            chk(pg.locator('.cw').count() == n_, f'{P} capture maigre après relance')
            pg.locator('.cw').first.click(); pg.click('#cpOk'); pg.wait_for_timeout(300); r = st(pg)
            chk(not r.get('maigre') and not r.get('offerN'), f'{P} capture maigre consommée')
        else: chk(False, f'{P} prix Capture maigre trouvé')
        ovclose(pg)

        # 3. réserve pleine : pactes parmi les bonus déjà tenus ; double et négatif
        put(pg, mk(7, bon={'grace': 1, 'choix': 2, 'etendard': 1}))
        cur(pg); o = set(pg.eval_on_selector_all('.pof', 'e=>e.map(x=>x.dataset.k)'))
        chk(o <= {'grace', 'choix', 'etendard'} and len(o) >= 2, f'{P} réserve pleine : {o}'); ovclose(pg)
        chk(pg.inner_text('#bres .bk[data-k=choix] i') == '2', f'{P} chiffre du double')
        put(pg, mk(7, rerolls=-1, bon={'bouclier': -1}))
        chk(pg.locator('#bres .bk.neg').count() == 2 and pg.inner_text('#bres .bk[data-k=relance] i') == '−1', f'{P} pastilles négatives')
        pg.click('#bres .bk[data-k=relance]'); pg.wait_for_timeout(200)
        chk('rembourser' in pg.inner_text('#ovBody'), f'{P} fiche du bonus négatif'); pg.click('#bkOk'); pg.wait_for_timeout(150)
        bcen = pg.evaluate("""()=>[...document.querySelectorAll('#bres .bk svg')].map(s=>{const a=s.getBoundingClientRect(),b=s.parentElement.getBoundingClientRect();return Math.max(Math.abs(a.x+a.width/2-b.x-b.width/2),Math.abs(a.y+a.height/2-b.y-b.height/2))})""")
        chk(bcen and max(bcen) < 0.6, f'{P} icônes des pastilles centrées')

        # 4. défis
        put(pg, mk(4, fz={'Garen': 2, 'Ahri': 1}))
        cur(pg)
        chk(pg.locator('.dfo').count() == 2 and pg.locator('.dfo .lv.f').count() == 1, f'{P} un défi facile et un difficile')
        t = pg.inner_text('#ovBody').upper(); chk('DÉFI · GAME 5' in t and 'RELÈVE UN DÉFI' in t and 'VICTOIRE' in t and 'DÉFAITE' in t, f'{P} écran du défi')
        chk(box_in(pg, W, H), f'{P} défi dans l\'écran')
        pg.click('#dNo'); pg.wait_for_timeout(400)
        chk(pg.locator('#gW').count() == 1 and pg.locator('.band').count() == 0 and pg.locator('.pk.fog').count() == 0, f'{P} refuser : game libre')
        res(pg, 'D'); chk(bon(pg, 'relance') == 0 and bon(pg, 'bouclier') == 0, f'{P} refuser ne coûte rien')
        # défi facile « moins joué » réussi
        for tr in range(30):
            put(pg, mk(4)); cur(pg)
            if pg.locator('.dfo').first.inner_text().find('moins joué') >= 0: break
        tgt = st(pg)['ev']['o'][0]['c']
        pg.locator('.dfo').first.click(); pg.click('#dOk'); pg.wait_for_timeout(400)
        chk(pg.locator('.band.bandD').count() == 1 and pg.locator(f'.pk.lockd[data-c={tgt}]').count() == 1 and pg.locator('.pk.fog').count() == 2, f'{P} champion imposé, autres grisés')
        other = [c for c in ('Ahri', 'Garen', 'Jinx') if c != tgt][0]
        pg.locator(f'.pk[data-c={other}]').click(force=True); chk(pg.locator(f'.pk[data-c={tgt}]').get_attribute('aria-pressed') == 'true', f'{P} grisé non sélectionnable')
        res(pg, 'V'); t = pg.inner_text('#ovBody').upper()
        chk('DÉFI RÉUSSI' in t and '+1 RELANCE' in t, f'{P} écran défi réussi'); chk(box_in(pg, W, H), f'{P} résultat dans l\'écran')
        pg.click('#erOk'); pg.wait_for_timeout(300); chk(bon(pg, 'relance') == 1 and st(pg)['log'][0].get('df') == 1, f'{P} +1 relance')
        chk(st(pg)['log'][0]['c'] == tgt, f'{P} game jouée avec le champion imposé')
        # défi facile raté : −1 (négatif) puis remboursement par le top 1
        for tr in range(30):
            put(pg, mk(4)); cur(pg)
            if 'moins joué' in pg.locator('.dfo').first.inner_text(): break
        pg.locator('.dfo').first.click(); pg.click('#dOk'); pg.wait_for_timeout(400); res(pg, 'D')
        t = pg.inner_text('#ovBody').upper(); chk('DÉFI ÉCHOUÉ' in t and '−1 RELANCE' in t and 'REMBOURSER' in t, f'{P} écran défi échoué')
        pg.click('#erOk'); pg.wait_for_timeout(300)
        chk(bon(pg, 'relance') == -1 and pg.locator('#bres .bk.neg').count() == 1, f'{P} relance à −1')
        cur(pg); res(pg, 'top'); pg.wait_for_timeout(300)
        if pg.locator('#bOk').count(): pg.click('#bOk'); pg.wait_for_timeout(500)
        chk(bon(pg, 'relance') == 0 and pg.locator('#bres .bk').count() == 0, f'{P} remboursé par la 1re place')
        ovclose(pg)
        # défi difficile build tiré au sort, raté
        for tr in range(30):
            put(pg, mk(4)); cur(pg)
            if 'build tiré' in pg.locator('.dfo').nth(1).inner_text(): break
        pg.locator('.dfo').nth(1).click(); pg.click('#dOk'); pg.wait_for_timeout(400)
        bt = st(pg)['gb']['b']; pills = pg.eval_on_selector_all('#ovBody .pk .bp', 'e=>e.map(x=>x.textContent)')
        chk(bt in ['AP', 'Tank', 'Bruiser', 'Létalité', 'Tireur', 'On-hit', 'AD', 'Support', 'Enclume'] and pills and all(x == bt for x in pills), f'{P} build tiré sur les pastilles {bt} {pills}')
        chk(bt in pg.inner_text('.band.bandD'), f'{P} build dans le bandeau')
        res(pg, 'D'); chk('−1 BOUCLIER' in pg.inner_text('#ovBody').upper(), f'{P} −1 bouclier'); pg.click('#erOk'); pg.wait_for_timeout(300)
        r = st(pg); chk(bon(pg, 'bouclier') == -1 and r['log'][0].get('b') == bt and not r.get('gb') and not r.get('ev'), f'{P} bouclier −1, build noté, état nettoyé')
        chk(st(pg)['build']['Ahri'] == 'AP', f'{P} le build tiré ne change pas le build du champion')
        # défi « plus fatigué » + inapplicable
        for tr in range(30):
            put(pg, mk(4, fz={'Garen': 2, 'Ahri': 1})); cur(pg)
            if 'plus fatigué' in pg.locator('.dfo').nth(1).inner_text(): break
        chk('Garen' in pg.locator('.dfo').nth(1).inner_text(), f'{P} le plus fatigué = Garen')
        pg.locator('.dfo').nth(1).click(); pg.click('#dOk'); pg.wait_for_timeout(400)
        chk(pg.locator('.pk.lockd[data-c=Garen]').count() == 1, f'{P} Garen imposé'); res(pg, 'V'); pg.click('#erOk'); pg.wait_for_timeout(300)
        chk(bon(pg, 'bouclier') == 1, f'{P} défi difficile réussi : +1 bouclier')
        nfat = 0
        for tr in range(12):
            put(pg, mk(4)); cur(pg); nfat += 'plus fatigué' in pg.inner_text('#ovBody'); ovclose(pg)
        chk(nfat == 0, f'{P} sans fatigue, jamais le défi du plus fatigué')
        put(pg, mk(4, team=('Ahri',))); cur(pg)
        chk(pg.locator('.dfo').count() == 1 and 'build tiré' in pg.inner_text('.dfo'), f'{P} seul avec des victoires : seul le défi du build'); ovclose(pg)
        # « gagne avec un champion sans victoire »
        lg = mk(4); lg['log'] = [l for l in lg['log'] if l['c'] != 'Jinx']
        for tr in range(30):
            put(pg, lg); cur(pg)
            if 'pas encore de victoire' in pg.locator('.dfo').first.inner_text(): break
        pg.locator('.dfo').first.click(); pg.click('#dOk'); pg.wait_for_timeout(400)
        chk(pg.locator('.pk.fog').count() == 2 and pg.locator('.pk[data-c=Jinx]:not(.fog)').count() == 1, f'{P} seuls les champions sans victoire')
        ovclose(pg)

        # 5. bouclier, grâce, large choix
        put(pg, mk(6, bon={'bouclier': 1}, ev={'g': 7, 'k': 'surp', 'st': 1, 's': None}))
        cur(pg)
        pg.click('#gL'); pg.wait_for_timeout(250); chk('Bouclier' in pg.inner_text('#ovBody'), f'{P} confirmation avec bouclier')
        pg.click('#ovBody button.defeat'); pg.wait_for_timeout(500); r = st(pg)
        chk(r['active'] in r['team'] and len(r['team']) == 3 and not r['dead'] and r['losses'] == 1 and r['log'][0].get('sh') == 1 and bon(pg, 'bouclier') == 0, f'{P} bouclier : reste dans la cordée')
        ovclose(pg); pg.click('#mtnIn .nd[data-g="7"]'); pg.wait_for_timeout(200)
        chk('Bouclier' in pg.inner_text('#ovBody'), f'{P} fiche de la game : bouclier'); ovclose(pg)
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(200)
        chk('Défaite · bouclier' in pg.inner_text('.log'), f'{P} journal : défaite · bouclier')
        pg.click('[data-t=grave]'); chk(pg.locator('.tomb').count() == 0, f'{P} cimetière vide'); pg.click('.sheet .close')
        put(pg, mk(8, bon={'grace': 1}, ev={'g': 9, 'k': '', 'st': 1}))
        cur(pg); pg.click('#gL'); pg.wait_for_timeout(250); chk('Grâce de capture' in pg.inner_text('#ovBody'), f'{P} confirmation avec grâce')
        pg.click('#ovBody button.defeat'); pg.wait_for_timeout(700)
        chk(pg.locator('#cpOk').count() == 1 and bon(pg, 'grace') == 0 and not st(pg).get('capMiss'), f'{P} grâce : recrue quand même')
        ovclose(pg)
        put(pg, mk(8, bon={'grace': 1, 'bouclier': 1}, team=('Ahri',)))
        cur(pg); pg.click('#gL'); pg.wait_for_timeout(250); pg.click('#ovBody button.defeat'); pg.wait_for_timeout(700)
        chk(pg.locator('#cpOk').count() == 1 and st(pg)['team'] == ['Ahri'], f'{P} seul + bouclier + grâce : reste et recrue')
        ovclose(pg)
        put(pg, mk(8, team=('Ahri',), bon={'grace': 1}))
        cur(pg); pg.click('#gL'); pg.wait_for_timeout(250); chk('Grâce' not in pg.inner_text('#ovBody'), f'{P} grâce inutile si la cordée tombe'); ovclose(pg)
        r = mk(9, bon={'choix': 1}); r['caps'] = 2; put(pg, r); pg.wait_for_timeout(300)
        chk(pg.locator('.cw').count() == 4 and 'Large choix' in pg.inner_text('#ovBody') and bon(pg, 'choix') == 0, f'{P} large choix : 4 champions')
        r2 = st(pg); r2['rerolls'] = 1; put(pg, r2); pg.wait_for_timeout(300)
        chk(pg.locator('.cw').count() == 4, f'{P} 4 champions après rechargement')
        pg.click('#cpRe'); pg.wait_for_timeout(300); chk(pg.locator('.cw').count() == 4, f'{P} 4 champions après relance')
        pg.locator('.cw').nth(3).click(); pg.click('#cpOk'); pg.wait_for_timeout(300)
        chk(not st(pg).get('offer4') and len(st(pg)['team']) == 4, f'{P} recrue prise, large choix consommé'); ovclose(pg)
        put(pg, st(pg) | {'caps': 2}); pg.wait_for_timeout(300); chk(pg.locator('.cw').count() == 3, f'{P} capture suivante : 3 champions'); ovclose(pg)

        # 6. stratège, étendard, réconciliation
        put(pg, mk(6, bon={'stratege': 1, 'etendard': 1}, ev={'g': 7, 'k': 'surp', 'st': 1, 's': None}))
        cur(pg); chk(pg.locator('#evStr').count() == 1, f'{P} bouton Stratège'); pg.click('#evStr'); pg.wait_for_timeout(300)
        chk(pg.locator('.brw').count() == 9 and pg.locator('#stOk').is_disabled() and box_in(pg, W, H), f'{P} 9 builds')
        pg.click('#stNo'); pg.wait_for_timeout(300); chk(pg.locator('#evStr').count() == 1 and bon(pg, 'stratege') == 1, f'{P} plus tard')
        pg.click('#evStr'); pg.wait_for_timeout(300); pg.click('.brw[data-b=Tank]'); pg.click('#stOk'); pg.wait_for_timeout(400)
        chk(bon(pg, 'stratege') == 0 and pg.locator('#evStr').count() == 0 and 'Tank' in pg.inner_text('.band.bandG') and all(x == 'Tank' for x in pg.eval_on_selector_all('#ovBody .pk .bp', 'e=>e.map(x=>x.textContent)')), f'{P} stratège : Tank pour cette game')
        a = st(pg)['active']; res(pg, 'V'); r = st(pg)
        chk(r['log'][0].get('b') == 'Tank' and r['log'][0].get('etd') == 1 and (r.get('pb') or {}).get(a) == 1 and bon(pg, 'etendard') == 0, f'{P} étendard : victoire comptée double')
        ovclose(pg); pg.click('#mtnIn .nd[data-g="7"]'); pg.wait_for_timeout(200)
        t = pg.inner_text('#ovBody'); chk('Étendard' in t and 'Tank' in t, f'{P} fiche de la game : étendard + build'); ovclose(pg)
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(200); pg.locator(f'.tlist .cw[data-c={a}]').click() if pg.locator(f'.tlist .cw[data-c={a}]').count() else pg.locator('.tlist .cw').first.click(); pg.wait_for_timeout(200)
        ovclose(pg)
        put(pg, mk(6, bon={'recon': 1}, idle={'Jinx': 8}, ev={'g': 7, 'k': 'surp', 'st': 1, 's': None}))
        chk(pg.locator('.fbad').inner_text() == '1', f'{P} un délaissé')
        pg.click('#bres .bk[data-k=recon]'); pg.wait_for_timeout(200); chk(pg.locator('#ovBody .vteam .pk[data-c=Jinx]').count() == 1, f'{P} choix du délaissé')
        pg.click('#ovBody .vteam .pk[data-c=Jinx]'); pg.wait_for_timeout(300)
        chk((st(pg).get('idle') or {}).get('Jinx', 0) == 0 and pg.locator('.fbad').count() == 0 and bon(pg, 'recon') == 0, f'{P} réconcilié'); ovclose(pg)
        put(pg, mk(6, bon={'recon': 1}))
        pg.click('#bres .bk[data-k=recon]'); pg.wait_for_timeout(200); chk('Aucun champion délaissé' in pg.inner_text('#ovBody'), f'{P} réconciliation gardée'); pg.click('#bkOk')

        # 7. surprises
        none = vo = 0
        for tr in range(24):
            put(pg, mk(3)); cur(pg); e = st(pg)['ev']
            if e.get('s') is None: none += 1; chk(pg.locator('#gW').count() == 1 and pg.locator('.band').count() == 0, f'{P} pas de surprise : game normale'); ovclose(pg); chk(pg.locator('#mtnIn .evm.evbig').count() == 0, f'{P} « ? » retiré')
            ovclose(pg)
        chk(5 <= none <= 19, f'{P} une fois sur deux environ ({none}/24)')
        put(pg, mk(3, ev={'g': 4, 'k': 'surp', 'st': 1, 's': 'mentor'}))
        cur(pg); chk('Le mentor'.upper() in pg.inner_text('.band').upper() and pg.locator('.pk.fog').count() == 0, f'{P} bandeau du mentor')
        a = st(pg)['active']; res(pg, 'V'); chk((st(pg).get('pb') or {}).get(a) == 1 and st(pg)['log'][0].get('sv') == 'mentor', f'{P} mentor : +1 palier')
        put(pg, mk(3, ev={'g': 4, 'k': 'surp', 'st': 1, 's': 'brouillard', 'fog': 'Garen'}))
        cur(pg); chk(pg.locator('.pk.drawn[data-c=Garen]').count() == 1 and pg.locator('.pk.fog').count() == 2 and pg.locator('.pk[data-c=Garen]').get_attribute('aria-pressed') == 'true', f'{P} brouillard : Garen tiré, autres embrumés')
        res(pg, 'V'); t = pg.inner_text('#ovBody').upper(); chk('BROUILLARD' in t and '+1 RELANCE' in t and pg.locator('.box.sv').count() == 1, f'{P} brouillard : +1 relance')
        pg.click('#erOk'); pg.wait_for_timeout(300); chk(bon(pg, 'relance') == 1, f'{P} relance du brouillard')
        put(pg, mk(3, ev={'g': 4, 'k': 'surp', 'st': 1, 's': 'brouillard', 'fog': 'Garen'})); cur(pg); res(pg, 'D'); chk(bon(pg, 'relance') == 0 and pg.locator('#erOk').count() == 0, f'{P} brouillard perdu : rien')
        ovclose(pg)
        # voyageur
        put(pg, mk(3, ev={'g': 4, 'k': 'surp', 'st': 0, 's': 'voyageur'}))
        cur(pg); chk(pg.locator('#vOk').count() == 1 and pg.locator('.cw').count() == 3 and pg.locator('.cw .bp').count() == 3, f'{P} voyageur : 3 champions avec build')
        chk('Choisis son champion' in pg.inner_text('#ovBody') and pg.inner_text('#vNo') == 'Refuser', f'{P} voyageur : textes')
        vo1 = st(pg)['ev']['vo']; chk(not set(vo1) & {'Ahri', 'Garen', 'Jinx'}, f'{P} champions hors cordée')
        pg.click('#vNo'); pg.wait_for_timeout(400); chk(pg.locator('#gW').count() == 1 and st(pg)['team'] == ['Ahri', 'Garen', 'Jinx'], f'{P} refus du voyageur'); ovclose(pg)
        put(pg, mk(3, ev={'g': 4, 'k': 'surp', 'st': 0, 's': 'voyageur'})); cur(pg); vo1 = st(pg)['ev']['vo']
        pg.reload(); pg.wait_for_timeout(400); cur(pg); chk(st(pg)['ev']['vo'] == vo1, f'{P} mêmes champions après rechargement')
        inn = vo1[1]; pg.locator('.cw').nth(1).click(); pg.click('#vOk'); pg.wait_for_timeout(450)
        chk('Qui part avec lui' in pg.inner_text('#ovBody') and pg.locator('#vGo').is_disabled() and box_in(pg, W, H), f'{P} voyageur étape 2')
        pg.click('.vteam .pk[data-c=Garen]'); pg.wait_for_timeout(150); chk(pg.locator('.vteam .pk.out[data-c=Garen]').count() == 1 and 'Garen part avec le voyageur' in pg.inner_text('#ovBody'), f'{P} résumé de l\'échange')
        pg.click('#vGo'); pg.wait_for_timeout(500); r = st(pg)
        chk(r['team'] == ['Ahri', inn, 'Jinx'] and r['voy'] == ['Garen'] and r['log'][0]['r'] == 'A' and r['log'][1]['r'] == 'Y' and r['build'].get(inn), f'{P} échange fait {r["team"]}')
        chk(pg.locator('#gW').count() == 1, f'{P} la game se joue ensuite'); res(pg, 'V')
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(200); t = pg.inner_text('.log')
        chk('Parti avec le voyageur' in t and 'Arrivé avec le voyageur' in t, f'{P} journal du voyageur')
        pg.click('[data-t=grave]'); chk(pg.locator('.tomb').count() == 0, f'{P} parti avec le voyageur : pas au cimetière'); pg.click('.sheet .close')
        r = st(pg); r['caps'] = 0; seen = set()
        for tr in range(6):
            put(pg, r); seen |= set(st(pg).get('offer') or []); r = st(pg); r.pop('offer', None)
        chk('Garen' not in seen and inn not in seen, f'{P} parti jamais proposé en capture'); ovclose(pg)

        # 8. ancienne sauvegarde, Panthéon en lecture seule, erreurs
        old = mk(1); [old.pop(k, None) for k in ('rerolls', 'top1')]
        put(pg, old); cur(pg); chk(pg.locator('.pof').count() >= 2, f'{P} ancienne sauvegarde : pacte'); ovclose(pg)
        pg.evaluate("localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify({next:9,runs:[{n:8,st:'fall',end:'16/12 20:00',r:%s}]}))" % json.dumps(mk(12, bon={'bouclier': 1}) | {'team': [], 'dead': [{'c': 'Ahri', 't': 'x'}]}))
        put(pg, mk(1)); pg.click('.fb[data-p=journal]'); pg.click('[data-t=pan]'); pg.wait_for_timeout(200); pg.locator('.prow').last.click(); pg.wait_for_timeout(500)
        chk(pg.locator('#pvIn .evm').count() == 0, f'{P} aperçu du Panthéon sans symboles')
        chk(not errs, f'{P} erreurs JS {errs[:2]}')
        pg.screenshot(path=srv.SHOTS + f'/ev_{W}.png'); ctx.close()
    b.close()
print(f'{ok} OK, {fail} échec(s)')
raise SystemExit(1 if fail else 0)
