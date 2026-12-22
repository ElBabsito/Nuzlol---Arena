# Version PC (validée le 17/12/2026) : grand écran ≥ 1024 px seulement, le téléphone ne change pas.
# Montagne dans une colonne de 720 px, décor nuit étoilée (lune, étoiles, 2 chaînes), cordée en médaillons en bas à gauche
# (fatigue = halo + badge, épuisé, délaissé, bulle nom + build au survol, clic = fiche), bulle au survol d'une game (clic = fiche de la game),
# molette, 3 touches (Échap = Options, Tab = Équipe, en bascule ; Espace = retour à la montagne) et cas interdits
# (Espace ne déclenche jamais le bouton qui a le focus, ne ferme pas les fenêtres obligatoires ; Tab ne déplace pas le focus ; champ de saisie libre),
# fenêtres grand format sans débordement (Équipe en rangée de 5 cartes verticales, starter et capture en 3 cartes côte à côte, fiche en colonnes,
# skins, builds, camp, Journal, Options, pacte, défi, résultat), passage téléphone ↔ PC au redimensionnement, plein écran F11 gardé en mémoire,
# appli installable (manifest). 1280×720, 1440×900, 1920×1080.
import os, json, copy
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
TEAM = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, team=TEAM, **kw):
    log = []
    for i in range(1, g + 1):
        r = 'D' if i in (7, 13) else 'V'
        e = {'c': team[i % len(team)] if r == 'V' else ('Yasuo' if i == 7 else 'Zed'), 'r': r, 't': '17/12 18:%02d' % (i % 60), 'h': i, 'sk': 0}
        if i in (4, 11): e['top'] = 1
        log.append(e)
        if i % 3 == 0 and i not in (7, 13): log.append({'c': team[(i // 3) % len(team)], 'r': 'C', 't': 'x', 'h': i})
    log.reverse()
    caps = len([l for l in log if l['r'] == 'C']); miss = g // 3 - caps
    r = {'n': 4, 'start': '17/12 18:00', 'team': list(team), 'dead': [{'c': 'Yasuo'}, {'c': 'Zed'}], 'active': team[0], 'wins': g - 2 if g >= 13 else g - (1 if g >= 7 else 0),
         'losses': 2 if g >= 13 else (1 if g >= 7 else 0), 'caps': caps, 'capMiss': miss, 'log': log,
         'build': {'Ahri': 'AP', 'Garen': 'Bruiser', 'Jinx': 'Tireur', 'Lux': 'AP', 'Thresh': 'Tank'}, 'rerolls': 1,
         'fz': {'Ahri': 4, 'Garen': 2}, 'idle': {'Thresh': 8}, 'camps': [g2 for g2 in (10, 20, 30, 40) if g2 <= g]}
    r.update(kw); return r
def put(pg, r):
    pg.evaluate(f"r=>localStorage.setItem('{SK}',JSON.stringify({{run:r}}))", r); pg.reload(); pg.wait_for_timeout(600)
def st(pg): return pg.evaluate(f"JSON.parse(localStorage.getItem('{SK}')||'{{}}').run")
ovh = lambda pg: pg.evaluate("document.getElementById('ov').hidden")
cls = lambda pg: pg.evaluate("document.getElementById('ovBody').classList[0]||''")
def inside(pg, W, H, sel='#ovBody'):
    b = pg.evaluate(f"(()=>{{const e=document.querySelector('{sel}');if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom,e.scrollWidth-e.clientWidth]}})()")
    return b and b[0] >= -1 and b[1] >= -1 and b[2] <= W + 1 and b[3] <= H + 1 and b[4] <= 1
def key(pg, k): pg.keyboard.press(k); pg.wait_for_timeout(350)
def shot(pg, n): pg.screenshot(path=os.path.join(srv.SHOTS, 'pc_' + n + '.png'))

with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in [(1280, 720), (1440, 900), (1920, 1080)]:
        tag = f'{W}×{H}'
        ctx = b.new_context(viewport={'width': W, 'height': H}); srv.routes(ctx, ev=True); pg = ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(600)
        # ---- accueil sans run : décor, colonne, pas de cordée, touches sans effet
        chk(pg.evaluate("getComputedStyle(document.getElementById('pcSky')).display")=='block', f'{tag} décor affiché')
        sky = pg.evaluate("(()=>{const s=document.querySelector('#pcSky svg');const r=s.getBoundingClientRect();return {w:r.width,h:r.height,moon:[...s.querySelectorAll('circle')].some(c=>c.getAttribute('fill')=='#EDE3C8'&&+c.getAttribute('r')>=30),poly:[...s.querySelectorAll('polygon')].map(p=>p.getAttribute('fill')),stars:s.querySelectorAll('circle[r=\"1\"],circle[r=\"0.7\"],circle[r=\"1.5\"]').length}})()")
        chk(abs(sky['w'] - W) < 2 and abs(sky['h'] - H) < 2, f'{tag} décor plein écran {sky}')
        chk(sky['moon'], f'{tag} lune')
        chk('#141D30' in sky['poly'] and '#0F1726' in sky['poly'], f'{tag} deux chaînes sombres')
        chk(sky['stars'] > 80, f'{tag} étoiles {sky["stars"]}')
        col = pg.evaluate("(()=>{const r=document.getElementById('mtnIn').getBoundingClientRect();return [r.left,r.width]})()")
        chk(abs(col[1] - 720) < 2 and abs(col[0] - (W - 720) / 2) < 12, f'{tag} colonne de 720 px centrée {col}')
        chk(pg.evaluate("document.querySelectorAll('#pcTeam .pcw').length") == 0, f'{tag} pas de cordée sans run')
        for k in ('Tab', 'Escape', 'Space'): key(pg, k)
        chk(ovh(pg), f'{tag} touches sans effet sans run')
        # ---- starter : Espace/Tab/Échap ne ferment pas, Espace ne déclenche pas le bouton qui a le focus
        pg.click('#start'); pg.mouse.move(1, 1); pg.wait_for_timeout(700)
        cards = pg.evaluate("[...document.querySelectorAll('.cards .cw')].map(c=>{const r=c.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})")
        chk(len(cards) == 3 and max(c[1] for c in cards) - min(c[1] for c in cards) < 3, f'{tag} starter : 3 cartes côte à côte {cards}')
        chk(all(c[3] > c[2] * 1.3 for c in cards), f'{tag} starter : cartes verticales')
        chk(pg.evaluate("getComputedStyle(document.querySelector('.cards .cd')).backgroundImage").count('skins/l/') == 1, f'{tag} starter : illustration verticale')
        chk(inside(pg, W, H), f'{tag} starter dans l’écran')
        pg.locator('.cards .cw').nth(1).click(); pg.wait_for_timeout(300)
        sc = pg.evaluate("[...document.querySelectorAll('.cards .cw')].map(c=>c.getBoundingClientRect().height)")
        chk(sc[1] > sc[0] and sc[1] > sc[2], f'{tag} starter : la carte choisie grossit')
        pg.focus('#pkOk'); key(pg, 'Space')
        chk(not ovh(pg) and '1er' in pg.inner_text('#ovBody h2'), f'{tag} Espace ne valide pas le bouton qui a le focus')
        key(pg, 'Tab'); key(pg, 'Escape')
        chk(not ovh(pg) and cls(pg) == 'sel', f'{tag} starter : Tab/Échap ne ferment pas')
        chk(pg.evaluate("document.activeElement.id") == 'pkOk', f'{tag} Tab ne déplace pas le focus')
        shot(pg, f'starter_{W}')
        pg.click('#pkOk'); pg.wait_for_timeout(500); pg.locator('.cards .cw').first.click(); pg.click('#pkOk'); pg.wait_for_timeout(600)
        key(pg, 'Space'); chk(not ovh(pg) and pg.locator('#duoGo').count() == 1, f'{tag} « Ta cordée » : Espace ne ferme pas')
        pg.click('#duoGo'); pg.wait_for_timeout(500)
        chk(pg.evaluate("document.querySelectorAll('#pcTeam .pcw').length") == 2, f'{tag} cordée de 2 après le départ')
        # ---- run de démo game 19
        put(pg, mk(19))
        n = pg.evaluate("document.querySelectorAll('#pcTeam .pcw').length"); chk(n == 5, f'{tag} cordée : 5 médaillons ({n})')
        pcb = pg.evaluate("[...document.querySelectorAll('#pcTeam .pcm')].map(b=>{const r=b.getBoundingClientRect();return [r.left,r.top,r.width,r.bottom]})")
        chk(all(abs(x[2] - 62) < 1 for x in pcb), f'{tag} médaillons de 62 px')
        chk(pcb[0][0] < 40 and pcb[-1][3] <= H - 10 and pcb[-1][3] > H - 40 and all(pcb[i][1] < pcb[i + 1][1] for i in range(4)), f'{tag} médaillons empilés en bas à gauche {pcb}')
        chk(pcb[0][0] + 62 < (W - 720) / 2 + 60, f'{tag} cordée hors du sentier')
        chk(pg.inner_text('#pcTeam .pcw:nth-child(1) .pcf') == '4/5' and 'hot' in pg.get_attribute('#pcTeam .pcw:nth-child(1) .pcm', 'class'), f'{tag} fatigue : halo + badge 4/5')
        chk(pg.inner_text('#pcTeam .pcw:nth-child(2) .pcf') == '2/5', f'{tag} fatigue 2/5')
        chk(pg.locator('#pcTeam .pcw:nth-child(3) .pcf').count() == 0, f'{tag} pas de badge sans fatigue')
        dl = pg.locator('#pcTeam .pcw:nth-child(5) .pcdl')
        chk(dl.count() == 1 and dl.inner_text().lower() == 'délaissé', f'{tag} étiquette Délaissé')
        dlb = dl.bounding_box(); chk(dlb and dlb['x'] > pcb[4][0] + 62, f'{tag} Délaissé à droite du médaillon')
        chk(not pg.locator('#pcTeam .pcw:nth-child(3) .pctt').is_visible(), f'{tag} bulle cachée sans survol')
        pg.hover('#pcTeam .pcw:nth-child(3) .pcm'); pg.wait_for_timeout(200)
        tt = pg.locator('#pcTeam .pcw:nth-child(3) .pctt')
        chk(tt.is_visible() and 'Jinx' in tt.inner_text() and 'TIREUR' in tt.inner_text().upper(), f'{tag} survol du médaillon : nom + build')
        pg.hover('#pcTeam .pcw:nth-child(5) .pcm'); pg.wait_for_timeout(200)
        chk(not dl.is_visible(), f'{tag} survol : bulle à la place de Délaissé')
        shot(pg, f'cordee_{W}')
        pg.click('#pcTeam .pcw:nth-child(4) .pcm'); pg.wait_for_timeout(500)
        chk(cls(pg) == 'fscr' and 'Lux' in pg.inner_text('#fName'), f'{tag} clic sur le médaillon = fiche')
        fb = pg.evaluate("(()=>{const a=document.querySelector('.fscr .fcard').getBoundingClientRect(),b=document.querySelector('.fscr .frows').getBoundingClientRect();return [a.right,b.left,a.top,b.top]})()")
        chk(fb[0] < fb[1], f'{tag} fiche en colonnes {fb}')
        chk(inside(pg, W, H), f'{tag} fiche dans l’écran')
        chk(pg.evaluate("getComputedStyle(document.querySelector('.fpic')).backgroundImage").split(',')[0].count('skins/p/') == 1, f'{tag} fiche : grande illustration')
        shot(pg, f'fiche_{W}')
        # surnom : la barre d'espace et Échap restent au champ de saisie
        pg.click('#fName'); pg.wait_for_timeout(300); inp = pg.locator('.nkbox input')
        inp.fill(''); inp.type('La Lumi'); pg.keyboard.press('Space'); inp.type('ere'); pg.wait_for_timeout(100)
        chk(inp.input_value() == 'La Lumi ere', f'{tag} espace tapé dans le surnom ({inp.input_value()})')
        pg.keyboard.press('Tab'); pg.wait_for_timeout(100); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
        chk(pg.locator('.nkbox').count() == 0 and cls(pg) == 'fscr', f'{tag} Échap dans le surnom ferme seulement la saisie')
        # Espace referme la fiche
        key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace : retour à la montagne depuis la fiche')
        # ---- Tab / Échap en bascule
        key(pg, 'Tab'); chk(cls(pg) == 'tscr' and not ovh(pg), f'{tag} Tab ouvre l’Équipe')
        tc = pg.evaluate("[...document.querySelectorAll('.tlist .cw')].map(c=>{const r=c.getBoundingClientRect();return [r.left,r.top,r.width,r.height]})")
        chk(len(tc) == 5 and max(c[1] for c in tc) - min(c[1] for c in tc) < 6 and all(c[3] > c[2] * 1.3 for c in tc), f'{tag} Équipe : rangée de 5 cartes verticales {tc}')
        chk(all(tc[i][0] + tc[i][2] <= tc[i + 1][0] for i in range(4)), f'{tag} Équipe : cartes sans chevauchement')
        chk(inside(pg, W, H) and all(c[0] >= 0 and c[0] + c[2] <= W and c[1] + c[3] <= H for c in tc), f'{tag} Équipe dans l’écran')
        chk(pg.evaluate("getComputedStyle(document.querySelector('.tlist .cd')).backgroundImage").split(',')[0].count('skins/p/') == 1, f'{tag} Équipe : grande illustration')
        chk(pg.locator('.pchint').is_visible(), f'{tag} Équipe : « Clic sur un champion : sa fiche »')
        nb = pg.evaluate("[...document.querySelectorAll('.tlist .cd')].map(d=>{const b=d.querySelector('b').getBoundingClientRect(),p=d.querySelector('.bp').getBoundingClientRect(),c=d.getBoundingClientRect();return [b.bottom<=p.top+1,b.left>=c.left-1&&b.right<=c.right+1,Math.abs((p.left+p.right)/2-(c.left+c.right)/2)<3]})")
        chk(all(all(x) for x in nb), f'{tag} Équipe : nom au-dessus de la pastille, centrés {nb}')
        shot(pg, f'equipe_{W}')
        key(pg, 'Tab'); chk(ovh(pg), f'{tag} 2e Tab referme l’Équipe')
        key(pg, 'Escape'); chk(not ovh(pg) and pg.locator('#ovBody .vol').count() > 0, f'{tag} Échap ouvre les Options')
        chk(inside(pg, W, H), f'{tag} Options dans l’écran')
        key(pg, 'Tab'); chk(cls(pg) == 'tscr', f'{tag} Tab depuis les Options = Équipe')
        key(pg, 'Escape'); chk(pg.locator('#ovBody .vol').count() > 0, f'{tag} Échap depuis l’Équipe = Options')
        key(pg, 'Escape'); chk(ovh(pg), f'{tag} 2e Échap referme les Options')
        # Journal, skins, builds : Espace ferme
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(400)
        chk(inside(pg, W, H), f'{tag} Journal dans l’écran'); shot(pg, f'journal_{W}')
        key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ferme le Journal')
        pg.click('#pcTeam .pcw:nth-child(1) .pcm'); pg.wait_for_timeout(400); pg.click('.frow[data-k=skin]'); pg.wait_for_timeout(800)
        chk(cls(pg) == 'sscr' and inside(pg, W, H), f'{tag} galerie des skins dans l’écran')
        cols = pg.evaluate("new Set([...document.querySelectorAll('.sgrid .st')].slice(0,8).map(e=>Math.round(e.getBoundingClientRect().top))).size")
        chk(cols <= 2, f'{tag} skins : plusieurs colonnes')
        key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ferme les skins')
        pg.click('#pcTeam .pcw:nth-child(2) .pcm'); pg.wait_for_timeout(400); pg.click('.frow[data-k=build]'); pg.wait_for_timeout(400)
        chk(cls(pg) == 'bscr' and inside(pg, W, H), f'{tag} builds dans l’écran')
        bt = pg.evaluate("[...document.querySelectorAll('.bscr .brw')].slice(0,3).map(e=>Math.round(e.getBoundingClientRect().top))")
        chk(len(set(bt)) == 1, f'{tag} builds en 3 colonnes')
        key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ferme les builds')
        # ---- focus sur un bouton + Espace : rien ne se déclenche
        pg.focus('.fb[data-p=team]'); key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ne déclenche pas le bouton Équipe qui a le focus')
        pg.focus('#cur'); key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ne déclenche pas « Game N »')
        # ---- survol d'une game : halo + bulle ; clic = fiche de la game
        nd = pg.locator('#mtnIn .nd[data-g="16"]'); nd.scroll_into_view_if_needed(); pg.wait_for_timeout(200); nd.hover(); pg.wait_for_timeout(250)
        tip = pg.locator('#pcTip')
        chk(tip.is_visible() and 'Game 16 · Garen' in tip.inner_text() and 'Victoire' in tip.inner_text() and 'clic pour la fiche' in tip.inner_text(), f'{tag} bulle de survol : {tip.inner_text() if tip.is_visible() else "cachée"}')
        chk(inside(pg, W, H, '#pcTip'), f'{tag} bulle dans l’écran')
        tb = tip.bounding_box(); nb2 = nd.bounding_box()
        chk(tb['x'] >= nb2['x'] + nb2['width'] or tb['x'] + tb['width'] <= nb2['x'], f'{tag} bulle à côté du médaillon')
        chk('rgb(230, 203, 134)' in pg.evaluate("getComputedStyle(document.querySelector('#mtnIn .nd[data-g=\"16\"]')).boxShadow"), f'{tag} halo doré au survol')
        for g, t in ((11, '1re place'), (13, 'Défaite')):
            x = pg.locator(f'#mtnIn .nd[data-g="{g}"]'); x.scroll_into_view_if_needed(); pg.wait_for_timeout(150); x.hover(); pg.wait_for_timeout(200)
            chk(t in tip.inner_text() and f'Game {g}' in tip.inner_text(), f'{tag} bulle game {g} : {t}')
        pg.mouse.move(W - 60, H - 60); pg.wait_for_timeout(150); chk(tip.is_hidden(), f'{tag} bulle cachée hors du médaillon')
        nd.scroll_into_view_if_needed(); nd.click(); pg.wait_for_timeout(400)
        chk(not ovh(pg) and 'Game 16' in pg.inner_text('#ovBody'), f'{tag} clic = fiche de la game')
        chk(tip.is_hidden(), f'{tag} bulle cachée à l’ouverture')
        key(pg, 'Space'); chk(ovh(pg), f'{tag} Espace ferme la fiche de la game')
        # ---- molette + Espace = retour à la game en cours
        pg.mouse.move(W // 2, H // 2); s0 = pg.evaluate("document.getElementById('mtn').scrollTop")
        pg.mouse.wheel(0, -1500); pg.wait_for_timeout(500); s1 = pg.evaluate("document.getElementById('mtn').scrollTop")
        chk(s1 < s0 - 500, f'{tag} molette : la montagne défile ({s0}→{s1})')
        pg.mouse.move(W - 60, H // 2); pg.mouse.wheel(0, 400); pg.wait_for_timeout(400)
        chk(pg.evaluate("document.getElementById('mtn').scrollTop") > s1 + 200, f'{tag} molette aussi sur le décor')
        pg.mouse.wheel(0, -3000); pg.wait_for_timeout(500)
        cy = pg.evaluate("document.getElementById('cur').getBoundingClientRect().top")
        chk(cy > H or cy < 0, f'{tag} game en cours hors de l’écran après défilement')
        key(pg, 'Space'); pg.wait_for_timeout(900)
        cy = pg.evaluate("document.getElementById('cur').getBoundingClientRect().top")
        chk(0 < cy < H, f'{tag} Espace ramène à la game en cours ({cy})')
        chk(ovh(pg), f'{tag} Espace sans fenêtre n’ouvre rien')
        # ---- résultat d'une game (souris seulement) et confirmation de défaite obligatoire
        pg.click('#cur'); pg.wait_for_timeout(500)
        if pg.locator('#gW').count() == 0:  # événement avant la game (pacte, défi, voyageur…)
            pass
        put(pg, mk(20)); pg.click('#cur'); pg.wait_for_timeout(500)
        chk(pg.locator('#gW').count() == 1 and inside(pg, W, H), f'{tag} écran de résultat')
        g3 = pg.evaluate("[...document.querySelectorAll('.col3>button')].map(b=>Math.round(b.getBoundingClientRect().top))")
        chk(len(set(g3)) == 1, f'{tag} résultat : 3 boutons côte à côte')
        shot(pg, f'resultat_{W}')
        for k in ('1', '2', '3', 'Enter'): key(pg, k)
        chk(st(pg)['wins'] + st(pg)['losses'] == 20, f'{tag} pas de résultat au clavier')
        pg.click('#gL'); pg.wait_for_timeout(400)
        for k in ('Space', 'Tab', 'Escape'): key(pg, k)
        chk(not ovh(pg) and pg.locator('#ovBody button.defeat').count() == 1, f'{tag} défaite à confirmer : ni Espace ni Tab ni Échap ne ferment')
        pg.evaluate("document.getElementById('ov').hidden=true")
        # ---- pacte (game 20) et défi (game 23) : obligatoires, en colonnes
        put(pg, mk(19)); pg.click('#cur'); pg.wait_for_timeout(500)
        chk(pg.locator('#ovBody .pof').count() == 3, f'{tag} pacte à la game 20')
        pt = pg.evaluate("[...document.querySelectorAll('#ovBody .pof')].map(b=>Math.round(b.getBoundingClientRect().top))")
        chk(len(set(pt)) == 1 and inside(pg, W, H), f'{tag} pacte : 3 offres côte à côte, dans l’écran')
        for k in ('Space', 'Tab', 'Escape'): key(pg, k)
        chk(pg.locator('#ovBody .pof').count() == 3 and not ovh(pg), f'{tag} pacte : ne se ferme pas au clavier')
        shot(pg, f'pacte_{W}')
        put(pg, mk(22)); pg.click('#cur'); pg.wait_for_timeout(500)
        if pg.locator('#ovBody .dfo').count():
            dt = pg.evaluate("[...document.querySelectorAll('#ovBody .dfo')].map(b=>Math.round(b.getBoundingClientRect().top))")
            chk(len(set(dt)) == 1 and inside(pg, W, H), f'{tag} défi : 2 défis côte à côte, dans l’écran')
            for k in ('Space', 'Tab', 'Escape'): key(pg, k)
            chk(pg.locator('#ovBody .dfo').count() >= 1 and not ovh(pg), f'{tag} défi : ne se ferme pas au clavier')
            shot(pg, f'defi_{W}')
        else: chk(False, f'{tag} défi attendu à la game 23 ({pg.inner_text("#ovBody")[:80]})')
        # ---- capture (cordée pleine) puis camp : obligatoires
        r = mk(21); r['caps'] -= 1; r['log'] = [l for l in r['log'] if not (l['r'] == 'C' and l['h'] == 21)]
        r['offer'] = ['Aatrox', 'XinZhao', 'JarvanIV']; r['offerB'] = {'Aatrox': 'Bruiser', 'XinZhao': 'Bruiser', 'JarvanIV': 'Bruiser'}
        put(pg, r); pg.wait_for_timeout(300)
        chk(cls(pg) == 'sel' and pg.locator('.cards .cw').count() == 3, f'{tag} capture ouverte')
        cc = pg.evaluate("[...document.querySelectorAll('.cards .cw')].map(c=>Math.round(c.getBoundingClientRect().top))")
        chk(max(cc) - min(cc) < 3 and inside(pg, W, H), f'{tag} capture : 3 cartes côte à côte')
        for k in ('Space', 'Tab', 'Escape'): key(pg, k)
        chk(cls(pg) == 'sel' and not ovh(pg), f'{tag} capture : ne se ferme pas au clavier')
        shot(pg, f'capture_{W}')
        r = mk(10); r['camps'] = []; r['reserve'] = ['Zed', 'Kayn']; r['dead'] = [{'c': 'Yasuo'}]
        put(pg, r); pg.wait_for_timeout(900)
        chk(cls(pg) == 'camp' and inside(pg, W, H), f'{tag} camp ouvert, dans l’écran')
        fr = pg.evaluate("(()=>{const a=document.querySelector('.cbody .fire').getBoundingClientRect(),b=document.querySelector('.cbody .tent').getBoundingClientRect();return [a.right,b.left]})()")
        chk(fr[0] <= fr[1] + 1, f'{tag} camp : feu à gauche, réserve à droite')
        for k in ('Space', 'Tab', 'Escape'): key(pg, k)
        chk(cls(pg) == 'camp' and not ovh(pg), f'{tag} camp : ne se ferme pas au clavier')
        shot(pg, f'camp_{W}')
        pg.click('#campGo'); pg.wait_for_timeout(400)
        # ---- téléphone ↔ PC au redimensionnement
        put(pg, mk(19))
        pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(500)
        chk(pg.evaluate("getComputedStyle(document.getElementById('pcSky')).display") == 'none', f'{tag}→390 décor caché')
        chk(pg.evaluate("document.querySelectorAll('#pcTeam .pcw').length") == 0, f'{tag}→390 cordée retirée')
        chk(abs(pg.evaluate("document.getElementById('mtnIn').getBoundingClientRect().width") - 390) < 2, f'{tag}→390 montagne pleine largeur')
        chk(pg.evaluate("getComputedStyle(document.getElementById('mtn')).backgroundImage").startswith('linear-gradient'), f'{tag}→390 fond du téléphone')
        key(pg, 'Tab'); chk(ovh(pg), f'{tag}→390 Tab sans effet sur téléphone')
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(400)
        chk(pg.evaluate("getComputedStyle(document.querySelector('.tlist')).flexDirection") == 'column', f'{tag}→390 Équipe en pile')
        pg.evaluate("document.getElementById('ov').hidden=true")
        pg.set_viewport_size({'width': W, 'height': H}); pg.wait_for_timeout(500)
        chk(pg.evaluate("document.querySelectorAll('#pcTeam .pcw').length") == 5, f'{tag} retour PC : cordée revenue')
        chk(abs(pg.evaluate("document.getElementById('mtnIn').getBoundingClientRect().width") - 720) < 2, f'{tag} retour PC : colonne 720')
        chk(pg.evaluate("document.querySelector('#pcSky svg').getBoundingClientRect().width") == W, f'{tag} retour PC : décor redessiné')
        # ---- plein écran F11 gardé en mémoire
        key(pg, 'F11'); pg.wait_for_timeout(400)
        o = pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-opts')||'{}')")
        chk(o.get('fs') is True, f'{tag} F11 : plein écran retenu ({o.get("fs")})')
        fs1 = pg.evaluate("!!document.fullscreenElement")
        pg.reload(); pg.wait_for_timeout(500); pg.mouse.click(W - 100, H // 2); pg.wait_for_timeout(500)
        fs2 = pg.evaluate("!!document.fullscreenElement")
        chk(fs1 == fs2, f'{tag} plein écran rétabli au premier clic ({fs1}/{fs2})')
        if fs2: key(pg, 'F11'); pg.wait_for_timeout(300)
        else: pg.evaluate("(()=>{const o=JSON.parse(localStorage.getItem('nuzlocke-arena-opts'));o.fs=false;localStorage.setItem('nuzlocke-arena-opts',JSON.stringify(o))})()")
        chk(pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-opts')).fs") is False, f'{tag} 2e F11 : fenêtre normale retenue')
        chk(not errs, f'{tag} erreurs : {errs}')
        ctx.close()
    # ---- installable sous Windows (Chrome / Edge) : manifest
    m = json.load(open(os.path.join(srv.ROOT, 'manifest.webmanifest')))
    chk(m.get('display') == 'standalone' and m.get('name') == 'Nuzlocke Arena' and m.get('short_name') == 'Nuzlocke', 'manifest : nom, affichage autonome')
    chk(any(i['sizes'] == '512x512' for i in m['icons']) and any(i['sizes'] == '192x192' for i in m['icons']), 'manifest : icônes 192 et 512')
    chk(m.get('start_url') and m.get('scope'), 'manifest : adresse de départ')
    b.close()
print(f'{ok}/{ok + fail} vérifications OK')
