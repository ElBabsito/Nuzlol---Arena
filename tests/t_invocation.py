# Invocation (19/12) : rareté à chaque arrivée de champions (starters, captures, relances), animation « étoiles + cercle »,
# appâts, shiny (build au choix, cadre orange partout, Panthéon), pactes « Large choix » / « Capture maigre »,
# toucher / touche = passer, rechargement, anciennes sauvegardes, animations réduites, sons ; 320/360/390 px et PC 1440
import os, json, time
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
st = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
N = {'med': 2, 'nor': 3, 'bt4': 3, 'btl': 3, 'epi': 4, 'leg': 3, 'epl': 4}
ANIM = "document.getElementById('ovBody').classList.contains('ivon')"
VIS = "[...document.querySelectorAll('#ovBody .cw')].every(e=>getComputedStyle(e).opacity==='1')"
OVER = """()=>{const B=document.getElementById('ovBody'),o=[];B.querySelectorAll('.cw,button,h2,.stp').forEach(e=>{const q=e.getBoundingClientRect();if(q.width&&(q.left<-1||q.right>innerWidth+1))o.push(e.id||e.className)});return o}"""
T = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, team=('Ahri', 'Garen'), caps=None):
    log = []
    for i in range(1, g + 1):
        log.append({'c': team[i % len(team)], 'r': 'V', 't': '19/12 08:%02d' % i, 'h': i, 'sk': 0})
        if i % 3 == 0: log.append({'c': T[2 + (i // 3) % 3], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    return {'n': 7, 'start': '19/12 08:00', 'team': list(team), 'dead': [], 'active': team[0], 'wins': g, 'losses': 0,
            'caps': g // 3 if caps is None else caps, 'log': log, 'build': {c: 'AP' for c in team}, 'rerolls': 0, 'top1': 0}
def put(pg, r, inv=None):
    pg.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", r)
    pg.evaluate(f"localStorage.setItem('__inv',{json.dumps(inv or '')})"); pg.reload(); pg.wait_for_timeout(500)
def win(pg):
    pg.click('#cur'); pg.wait_for_timeout(300); pg.click('#gW'); pg.wait_for_timeout(700)
def endanim(pg, tmax=15):
    t0 = time.time()
    while pg.evaluate(ANIM) and time.time() - t0 < tmax: pg.wait_for_timeout(100)
    pg.wait_for_timeout(750); return time.time() - t0
INIT = """localStorage.setItem('nuzlocke-arena-opts',JSON.stringify({sfx:%s,vib:false,vs:80,amb:false}));
 const f=localStorage.getItem('__inv');if(f)window.__nzInv=f;window.__nzSnd=[];%s"""
def newctx(b, W, H, fast=True, sfx=False, rm=False):
    ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=W < 1024,
                        reduced_motion='reduce' if rm else 'no-preference')
    srv.routes(ctx, inv=True); ctx.add_init_script(INIT % ('true' if sfx else 'false', 'window.__nzInvFast=1;' if fast else ''))
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(6000)
    pg.goto(URL); pg.wait_for_timeout(400); return ctx, pg, errs
def startOpen(pg, tier):
    pg.evaluate(f"localStorage.removeItem('{SK}');localStorage.setItem('__inv',{json.dumps(tier)})"); pg.reload(); pg.wait_for_timeout(400)
    pg.click('#start'); pg.wait_for_selector('#pkOk'); pg.wait_for_timeout(60)

with sync_playwright() as p:
    b = p.chromium.launch()
    # ---------- 1) tirage : pourcentages ----------
    ctx, pg, errs = newctx(b, 390, 844)
    R = pg.evaluate("""()=>{const o={};const go=(k,f,n)=>{const c={};for(let i=0;i<n;i++){const v=invRoll(f);c[v.t]=(c[v.t]||0)+1;
        const IVN={med:2,nor:3,bt4:3,btl:3,epi:4,leg:3,epl:4};if(v.n!==IVN[v.t]||v.l!==(v.t==='leg'||v.t==='epl'))c.bad=(c.bad||0)+1}o[k]=c};
      go('libre',{},400000);go('large',{large:1},100000);go('maigre',{maigre:1},20000);go('maigreLarge',{maigre:1,large:1},20000);return o}""")
    L = R['libre']; n = 400000; pc = lambda k: L.get(k, 0) / n * 100
    chk(not L.get('bad'), f'tirage : nombre de champions et shiny cohérents {L}')
    chk(0.85 < pc('med') < 1.15, f'médiocre ≈ 1 % ({pc("med"):.2f})')
    chk(abs(pc('epi') + pc('epl') - 24.75) < .5, f'4e étoile ≈ 25 % du reste ({pc("epi")+pc("epl"):.2f})')
    chk(abs(pc('leg') + pc('epl') - 14.85) < .45, f'légendaire ≈ 15 % du reste ({pc("leg")+pc("epl"):.2f})')
    chk(abs(pc('epl') - 3.71) < .25, f'les deux à la fois ≈ 3,7 % ({pc("epl"):.2f})')
    nor = .99 * .75 * .85 * 100
    chk(abs(pc('bt4') - nor * .12) < .4 and abs(pc('btl') - nor * .08) < .35 and abs(pc('nor') - nor * .8) < .6, f'appâts 12 % / 8 % des normaux ({pc("bt4"):.2f} / {pc("btl"):.2f} / normal {pc("nor"):.2f})')
    Lg = R['large']; chk(set(Lg) <= {'epi', 'epl'} and abs(Lg.get('epl', 0) / 1000 - 15) < 1, f'Large choix : épique garanti, légendaire 15 % {Lg}')
    chk(R['maigre'] == {'med': 20000}, f'Capture maigre : toujours médiocre {R["maigre"]}')
    chk(R['maigreLarge'] == {'bt4': 20000}, f'Maigre + Large : 3 champions (une étoile arrive, une s\'éteint) {R["maigreLarge"]}')
    ctx.close()

    # ---------- 2) starters : chaque rareté, téléphone ----------
    for W, H in ((390, 844), (360, 740), (320, 568)):
        ctx, pg, errs = newctx(b, W, H)
        for tier in (['nor', 'med', 'epi', 'leg', 'epl', 'bt4', 'btl'] if W == 390 else ['epl', 'med', 'leg']):
            startOpen(pg, tier)
            chk(pg.evaluate(ANIM) and pg.locator('#ov canvas.ivc').count() == 2, f'{W} {tier} : animation lancée (2 calques)')
            chk(not pg.evaluate(VIS), f'{W} {tier} : cartes cachées pendant l\'animation')
            d = endanim(pg)
            n_ = pg.locator('#ovBody .cw').count()
            chk(n_ == N[tier], f'{W} {tier} : {N[tier]} champions ({n_})')
            chk(pg.evaluate(VIS) and pg.locator('#ov canvas.ivc').count() == 0, f'{W} {tier} : cartes visibles, calques retirés')
            sh = pg.locator('#ovBody .cw.shiny').count()
            chk(sh == (1 if tier in ('leg', 'epl') else 0), f'{W} {tier} : shiny ({sh})')
            chk(pg.locator('#ovBody .cw.repi').count() == (N[tier] - sh if tier in ('epi', 'epl') else 0), f'{W} {tier} : cadres violets')
            chk(pg.locator('#ovBody .cw.rmed').count() == (2 if tier == 'med' else 0), f'{W} {tier} : cadres gris')
            tag = ' '.join(pg.inner_text('#ovBody').split())
            exp = {'med': 'Médiocre · 2 champions', 'epi': 'Épique · 4 champions', 'leg': 'Légendaire · un shiny', 'epl': 'Épique + ★ Légendaire'}.get(tier)
            chk((exp in tag) if exp else ('Épique' not in tag and 'Légendaire' not in tag and 'Médiocre' not in tag), f'{W} {tier} : bandeau ({tag[:90]!r})')
            if tier == 'epl': chk(pg.locator('#ovBody .ivrb').count() == 1, f'{W} epl : un seul bandeau (place)')
            if sh: chk('Build au choix' in pg.inner_text('#ovBody .cw.shiny') and pg.locator('#ovBody .cw.shiny .ivbadge').count() == 1, f'{W} {tier} : pastille « Build au choix » et badge Shiny')
            chk(pg.is_disabled('#pkOk') and pg.evaluate(OVER) == [], f'{W} {tier} : « Suivant » grisé, pas de débordement {pg.evaluate(OVER)}')
            if W == 390: pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_{tier}.png'))
        # toucher pendant l'animation : passe sans choisir ni fermer (l'écran du 1er starter se ferme d'un toucher à côté d'habitude)
        for k in range(3):
            startOpen(pg, 'epl'); pg.wait_for_timeout(150)
            pg.mouse.click(W // 2, H // 2 + (k - 1) * 120); pg.wait_for_timeout(150)
            chk(not pg.evaluate(ANIM) and pg.is_visible('#ov'), f'{W} toucher {k} : animation passée, fenêtre toujours ouverte')
            pg.wait_for_timeout(700)
            chk(pg.locator('#ovBody .cw[aria-pressed=true]').count() == 0 and pg.evaluate(VIS), f'{W} toucher {k} : aucun champion choisi, cartes visibles')
        chk(not errs, f'{W} erreurs : {errs[:3]}')
        ctx.close()

    # ---------- 3) durées réelles (sans accélération) ----------
    ctx, pg, errs = newctx(b, 390, 844, fast=False)
    for tier, lo, hi in (('nor', 6.8, 9.6), ('med', 7.4, 10), ('epi', 7.6, 10.4), ('leg', 8.4, 11.2), ('epl', 10.2, 13.2), ('bt4', 8.4, 11.2), ('btl', 7.2, 10)):
        startOpen(pg, tier); t0 = time.time()
        while pg.evaluate(ANIM) and time.time() - t0 < 16: pg.wait_for_timeout(50)
        d = time.time() - t0
        chk(lo <= d <= hi, f'durée {tier} : {d:.1f} s (attendu {lo}–{hi})')
        if tier == 'leg': pass
    chk(not errs, f'durées : erreurs {errs[:3]}')
    # captures au bon moment (légendaire, double, appât)
    for tier, ts in (('leg', (2.2, 4.6, 6.4, 7.1)), ('epl', (5.4, 8.2)), ('bt4', (6.0, 7.2)), ('btl', (5.8, 6.6))):
        startOpen(pg, tier); t0 = time.time()
        for i, tt in enumerate(ts):
            while time.time() - t0 < tt: pg.wait_for_timeout(20)
            pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_anim_{tier}_{i+1}.png'))
        endanim(pg)
    ctx.close()

    # ---------- 4) shiny au starter : build au choix, partout ensuite ----------
    ctx, pg, errs = newctx(b, 390, 844)
    startOpen(pg, 'leg'); endanim(pg)
    c = pg.get_attribute('#ovBody .cw.shiny', 'data-c')
    pg.click('#ovBody .cw.shiny'); pg.click('#pkOk'); pg.wait_for_timeout(300)
    bl = pg.locator('.brw').all_inner_texts(); exp = pg.evaluate("c=>__nzInvT.builds(c)", c)
    chk([x.strip() for x in bl] == exp, f'shiny {c} : builds proposés {bl} / {exp}')
    chk('Shiny' in pg.inner_text('#ovBody h2') and pg.is_disabled('#shOk'), 'écran du build shiny : titre, bouton grisé')
    pg.mouse.click(5, 5); pg.wait_for_timeout(200); chk(pg.locator('#shOk').count() == 1, 'écran du build shiny : ne se ferme pas d\'un toucher à côté')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_build_shiny.png'))
    pick = exp[-1]; pg.click(f'.brw[data-b="{pick}"]'); chk(pg.inner_text('#shOk').strip() == 'Prendre ' + pick, 'bouton « Prendre … »')
    pg.click('#shOk'); pg.wait_for_timeout(500)
    chk('2e starter' in pg.inner_text('#ovBody h2') and pg.locator('#ovBody .stp img.shy').count() == 1, '2e écran : rappel du 1er starter en shiny')
    endanim(pg); pg.click('#ovBody .cw:not(.shiny) >> nth=0'); c2 = pg.get_attribute('#ovBody .cw[aria-pressed=true]', 'data-c'); pg.click('#pkOk'); pg.wait_for_timeout(500)
    chk(pg.locator('.duo2 .med img.shy').count() == 1 and 'Shiny' in pg.inner_text('.duo2'), '« Ta cordée » : shiny marqué')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_cordee.png'))
    pg.click('#duoGo'); pg.wait_for_timeout(700); r = st(pg)
    chk(r.get('shiny') == {c: 1} and r['build'][c] == pick, f'run : shiny et build gardés {r.get("shiny")} {r["build"]}')
    pg.click('.fb[data-p="team"]'); pg.wait_for_timeout(400)
    chk(pg.locator(f'.tlist .cw.shiny[data-c="{c}"]').count() == 1 and pg.locator('.tlist .cw.shiny').count() == 1, 'Équipe : cadre shiny')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_equipe.png'))
    pg.click(f'.tlist .cw[data-c="{c}"]'); pg.wait_for_timeout(400)
    chk(pg.locator('.fcard.shiny .ivbadge').count() == 1, 'fiche : carte shiny + badge')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_fiche.png'))
    # légende (7 victoires) + shiny : orange garde la priorité, liseré doré
    r['log'] = [{'c': c, 'r': 'V', 't': 'x', 'h': i, 'sk': 0} for i in range(7, 0, -1)]; r['wins'] = 7; r['caps'] = 2; put(pg, r)
    pg.click('.fb[data-p="team"]'); pg.wait_for_timeout(400)
    bgc = pg.evaluate(f"getComputedStyle(document.querySelector('.tlist .cw[data-c=\"{c}\"]')).backgroundImage")
    chk('255, 179, 71' in bgc or 'rgb(255, 179, 71)' in bgc, f'shiny + légende : cadre orange ({bgc[:80]})')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_equipe_legende.png'))
    pg.keyboard.press('Escape'); pg.evaluate("close()"); pg.wait_for_timeout(200)
    chk(pg.locator('.med img.shy').count() >= 1, f'montagne : médaillon shiny ({pg.locator(".med img.shy").count()})')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_montagne.png'))
    # Panthéon : la run archivée garde son shiny
    pg.evaluate("archive('fall')"); n_ = r['n']
    pg.evaluate(f"openRun({n_})"); pg.wait_for_timeout(500)
    t = pg.inner_text('#ovBody') if pg.is_visible('#ovBody') else pg.inner_text('body')
    chk(f'Shiny : {pg.evaluate("c=>__nzInvT.nm(c)", c)}' in t, f'Panthéon : moment fort « Shiny » ({t[:120]!r})')
    chk(pg.locator('.rteam .med img.shy').count() == 1, 'Panthéon : cordée avec le shiny')
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_pantheon.png'))
    chk(not errs, f'shiny : erreurs {errs[:3]}')
    ctx.close()

    # ---------- 5) captures : raretés, pactes, relance, rechargement ----------
    for W, H in ((390, 844), (360, 740)):
        ctx, pg, errs = newctx(b, W, H)
        for tier in ('epi', 'med', 'leg', 'bt4'):
            put(pg, mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0), tier); win(pg)
            chk(pg.locator('#cpOk').count() == 1 and pg.evaluate(ANIM), f'{W} capture {tier} : animation au round gagné')
            endanim(pg); chk(pg.locator('#ovBody .cw').count() == N[tier] and pg.evaluate(VIS), f'{W} capture {tier} : {N[tier]} champions')
        # shiny capturé
        put(pg, mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0), 'leg'); win(pg); endanim(pg)
        c = pg.get_attribute('#ovBody .cw.shiny', 'data-c'); pg.click('#ovBody .cw.shiny'); pg.click('#cpOk'); pg.wait_for_timeout(300)
        chk(pg.locator('#shOk').count() == 1, f'{W} capture shiny : choix du build'); pg.click('.brw >> nth=0'); bsel = pg.get_attribute('.brw >> nth=0', 'data-b'); pg.click('#shOk'); pg.wait_for_timeout(500)
        r = st(pg); chk(r.get('shiny', {}).get(c) == 1 and r['build'][c] == bsel and c in r['team'] and r['log'][0].get('shy') == 1 and not r.get('inv'), f'{W} capture shiny : gardé ({r.get("shiny")}, {r["build"].get(c)})')
        chk('Capture réussie' in pg.inner_text('#ovBody'), f'{W} capture shiny : fenêtre « Capture réussie »')
        # relance : nouveau tirage + animation complète
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['rerolls'] = 1; put(pg, r, 'nor'); win(pg); endanim(pg)
        first = [pg.get_attribute(f'#ovBody .cw >> nth={k}', 'data-c') for k in range(3)]
        pg.evaluate("window.__nzInv='epi'"); pg.click('#cpRe'); pg.wait_for_timeout(150)
        chk(pg.evaluate(ANIM), f'{W} relance : animation rejouée'); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 4 and pg.locator('#cpRe').count() == 0, f'{W} relance : nouveau tirage (épique, 4) et plus de relance')
        # rechargement pendant le choix : mêmes cartes, pas d'animation
        r = st(pg); offer = r['offer']; pg.reload(); pg.wait_for_timeout(900)
        chk(pg.locator('#cpOk').count() == 1 and not pg.evaluate(ANIM) and [pg.get_attribute(f'#ovBody .cw >> nth={k}', 'data-c') for k in range(4)] == offer, f'{W} rechargement : mêmes 4 champions, sans animation')
        chk('Épique · 4 champions' in pg.inner_text('#ovBody'), f'{W} rechargement : bandeau gardé')
        # pacte « Capture maigre » (pas de rareté forcée)
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['maigre'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 2 and 'Capture maigre · 2 champions' in pg.inner_text('#ovBody'), f'{W} pacte Capture maigre : médiocre, 2 champions')
        chk(st(pg).get('ivM') == 1 and 'maigre' not in st(pg), f'{W} maigre noté pour les relances')
        # bonus « Large choix »
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer4'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 4 and st(pg)['inv']['t'] in ('epi', 'epl'), f'{W} Large choix : épique garanti ({st(pg)["inv"]["t"]})')
        # maigre + large : 3
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer4'] = 1; r['maigre'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 3, f'{W} maigre + large : 3 champions')
        pg.click('#ovBody .cw >> nth=0'); pg.click('#cpOk'); pg.wait_for_timeout(500); r = st(pg)
        chk(not any(k in r for k in ('inv', 'ivM', 'offer', 'offer4')), f'{W} après capture : plus de reste ({[k for k in ("inv","ivM","offer","offer4") if k in r]})')
        # ancienne sauvegarde avec une offre en cours (sans rareté)
        r = mk(3, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer'] = ['Jinx', 'Zed', 'Vi']; r['offerB'] = {'Jinx': 'AP', 'Zed': 'AD', 'Vi': 'Tank'}; put(pg, r); pg.wait_for_timeout(400)
        if pg.locator('#cpOk').count() == 0: pg.evaluate('capture()'); pg.wait_for_timeout(300)
        chk(pg.locator('#cpOk').count() == 1 and not pg.evaluate(ANIM) and pg.locator('#ovBody .cw').count() == 3 and pg.evaluate(VIS), f'{W} ancienne offre : affichée telle quelle, sans animation')
        chk(not errs, f'{W} captures : erreurs {errs[:3]}')
        ctx.close()

    # ---------- 6) PC ----------
    for W, H in ((1440, 900), (1920, 1080), (1280, 720)):
        ctx, pg, errs = newctx(b, W, H)
        startOpen(pg, 'epl'); chk(pg.evaluate(ANIM), f'{W} PC : animation')
        pg.wait_for_timeout(150); pg.keyboard.press('Space'); pg.wait_for_timeout(200)
        chk(not pg.evaluate(ANIM) and pg.is_visible('#ov') and pg.locator('#pkOk').count() == 1, f'{W} PC : Espace passe l\'animation sans quitter l\'écran')
        pg.wait_for_timeout(700)
        ys = [round(pg.locator(f'#ovBody .cw >> nth={k}').bounding_box()['y']) for k in range(4)]
        chk(len(set(ys)) == 1 and pg.evaluate(OVER) == [], f'{W} PC : 4 cartes côte à côte {ys}')
        pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_pc_{W}.png'))
        startOpen(pg, 'leg'); pg.wait_for_timeout(150); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        chk(not pg.evaluate(ANIM) and pg.locator('#pkOk').count() == 1 and pg.is_visible('#ov'), f'{W} PC : Échap passe l\'animation sans ouvrir les Options')
        chk(not errs, f'{W} PC : erreurs {errs[:3]}')
        ctx.close()
    ctx, pg, errs = newctx(b, 1440, 900, fast=False)
    startOpen(pg, 'leg'); t0 = time.time()
    while time.time() - t0 < 6.9: pg.wait_for_timeout(20)
    pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_pc_anim.png')); endanim(pg); ctx.close()

    # ---------- 7) animations réduites ----------
    ctx, pg, errs = newctx(b, 390, 844, rm=True)
    startOpen(pg, 'epl')
    chk(not pg.evaluate(ANIM) and pg.locator('#ov canvas.ivc').count() == 0 and pg.locator('#ovBody .cw').count() == 4 and pg.locator('#ovBody .cw.shiny').count() == 1, 'animations réduites : écran direct, rareté et shiny gardés')
    ctx.close()

    # ---------- 8) sons ----------
    ctx, pg, errs = newctx(b, 390, 844, sfx=True)
    for tier, want in (('leg', ['inv:circle', 'inv:fall', 'inv:chime0', 'inv:drone', 'inv:beat10', 'inv:shimmer', 'inv:boom', 'inv:shycard', 'card']),
                       ('epi', ['inv:ting', 'inv:chime3']), ('med', ['inv:fizz']), ('nor', ['inv:sigh']), ('btl', ['inv:shimmer', 'inv:fizz'])):
        pg.evaluate('window.__nzSnd=[]'); startOpen(pg, tier); pg.evaluate('window.__nzSnd=window.__nzSnd||[]'); endanim(pg)
        got = [x[0] for x in pg.evaluate('window.__nzSnd')]
        chk(all(w in got for w in want), f'sons {tier} : {[w for w in want if w not in got]} manquants ({got[:14]})')
    chk(not errs, f'sons : erreurs {errs[:3]}')
    ctx.close()
    ctx, pg, errs = newctx(b, 390, 844, sfx=False); startOpen(pg, 'leg'); endanim(pg)
    chk(not [x for x in pg.evaluate('window.__nzSnd') if x[0].startswith('inv:')], 'sons coupés : aucun son d\'invocation')
    ctx.close()
    b.close()
print(f'{ok} vérifs OK, {fail} échec(s)')
