# Invocation : rareté à chaque arrivée de champions (starters, captures, relances) ; depuis le 20/12, une VIDÉO par rareté
# (vid/inv16b-*.webm, 16:9 depuis le 21/12) remplace l'animation « étoiles + cercle » : éclair au bon moment, cartes en alternance gauche/droite par-dessus
# la dernière image, cadres dorés, plus de bandeau de rareté, 4 cartes sans défiler ; shiny (build + skin au choix, notification,
# build à volonté), pactes, premier tirage impossible à passer / relance passée d'un toucher, rechargement, vidéo absente, animations réduites, sons ; 320 → 412 px et PC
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
ANIM = "(()=>{const B=document.getElementById('ovBody');return B.classList.contains('ivon')||B.classList.contains('ivarr')})()"
VID = "document.getElementById('ovBody').classList.contains('ivon')"
IVV = {'nor': 8.5, 'med': 8.5, 'epi': 11.541667, 'leg': 11.5, 'epl': 14.541667, 'bt4': 14.541667, 'btl': 11.5}
GOLD = "[...document.querySelectorAll('#ovBody .cw:not(.shiny)')].every(e=>getComputedStyle(e).backgroundImage.includes('200, 168, 90'))"
FIT = "(()=>{const B=document.getElementById('ovBody');const c=[...B.querySelectorAll('.cw')].map(e=>e.getBoundingClientRect());return B.scrollHeight<=B.clientHeight+1&&c.every(q=>q.top>=-1&&q.bottom<=innerHeight+1)&&document.getElementById(document.querySelector('.selbar .big').id).getBoundingClientRect().bottom<=innerHeight+1})()"
NAMES = "[...document.querySelectorAll('#ovBody .cw.shiny .nt')].every(n=>n.scrollWidth<=n.clientWidth+1)&&[...document.querySelectorAll('#ovBody .cw.shiny .cd b')].every(b=>parseFloat(getComputedStyle(b).fontSize)>=20)"
SHYOV = "(()=>{const a=document.querySelector('#ovBody .cw.shiny .ivbadge'),b=document.querySelector('#ovBody .cw.shiny .ivbp'),n=document.querySelector('#ovBody .cw.shiny .nt');if(!a)return true;const r=[a,b,n].map(e=>e.getBoundingClientRect());const x=(p,q)=>p.left<q.right&&q.left<p.right&&p.top<q.bottom&&q.top<p.bottom;return !x(r[0],r[1])&&!x(r[1],r[2])&&!x(r[0],r[2])})()"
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
def endanim(pg, tmax=25):
    t0 = time.time()
    while pg.evaluate(ANIM) and time.time() - t0 < tmax: pg.wait_for_timeout(100)
    pg.wait_for_timeout(750); return time.time() - t0
INIT = """window.__nzNoVidPre=1;localStorage.setItem('nuzlocke-arena-opts',JSON.stringify({sfx:%s,vib:false,vs:80,amb:false}));
 const f=localStorage.getItem('__inv');if(f)window.__nzInv=f;window.__nzSnd=[];%s"""
def newctx(b, W, H, fast=True, sfx=False, rm=False):
    ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=W < 1024,
                        reduced_motion='reduce' if rm else 'no-preference')
    srv.routes(ctx, inv=True); ctx.add_init_script(INIT % ('true' if sfx else 'false', 'window.__nzInvFast=1;' if fast else ''))
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(6000)
    pg.vids = []; pg.on('request', lambda r: pg.vids.append(r.url.split('/')[-1]) if '/vid/' in r.url else None)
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

    # ---------- 2) starters : chaque rareté = sa vidéo, téléphone ----------
    for W, H in ((390, 844), (393, 873), (360, 740), (412, 915), (320, 568)):
        ctx, pg, errs = newctx(b, W, H)
        for tier in (['nor', 'med', 'epi', 'leg', 'epl', 'bt4', 'btl'] if W in (390, 393) else ['epl', 'epi', 'med', 'leg']):
            pg.vids.clear(); startOpen(pg, tier); pg.wait_for_timeout(250)
            chk(pg.evaluate(VID) and pg.locator('#ov .ivv video').count() == 1, f'{W} {tier} : vidéo lancée')
            chk(f'inv16b-{tier}.webm' in pg.vids and len(set(pg.vids)) == 1, f'{W} {tier} : bonne vidéo ({pg.vids})')
            chk(not pg.evaluate(VIS) or not pg.evaluate("getComputedStyle(document.querySelector('#ovBody .cards')).visibility==='visible'"), f'{W} {tier} : cartes cachées pendant la vidéo')
            chk(pg.evaluate("(()=>{const v=document.querySelector('.ivv video');return !v.paused&&v.currentTime>0})()"), f'{W} {tier} : la vidéo joue')
            d = endanim(pg)
            rev = pg.evaluate('window.__nzIvRev')
            chk(rev is not None and IVV[tier] - .05 <= rev <= IVV[tier] + .45, f'{W} {tier} : éclair au bon moment ({rev} / {IVV[tier]})')
            n_ = pg.locator('#ovBody .cw').count()
            chk(n_ == N[tier], f'{W} {tier} : {N[tier]} champions ({n_})')
            chk(pg.evaluate(VIS) and pg.locator('.ivv.ivdone .ivdim').count() == 1, f'{W} {tier} : cartes visibles, dernière image de la vidéo derrière le fond')
            chk(abs(pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.ivdim')).opacity)") - .85) < .02, f'{W} {tier} : fond à 85 %')
            sh = pg.locator('#ovBody .cw.shiny').count()
            chk(sh == (1 if tier in ('leg', 'epl') else 0), f'{W} {tier} : shiny ({sh})')
            chk(pg.evaluate(GOLD) and pg.locator('#ovBody .cw.repi,#ovBody .cw.rmed').count() == 0, f'{W} {tier} : cadre doré pour toutes les cartes')
            tag = ' '.join(pg.inner_text('#ovBody').split())
            chk(not any(x in tag for x in ('Épique', 'Légendaire', 'Médiocre', 'champions', 'un shiny')) and pg.locator('#ovBody .ivrb,#ovBody .ivtag').count() == 0, f'{W} {tier} : aucun bandeau de rareté ({tag[:90]!r})')
            if sh: chk('Build et skin au choix' in pg.inner_text('#ovBody .cw.shiny') and pg.locator('#ovBody .cw.shiny .ivbadge').count() == 1, f'{W} {tier} : pastille « Build et skin au choix » et badge Shiny')
            chk(pg.evaluate(NAMES), f'{W} {tier} : noms entiers (shiny compris)')
            chk(pg.evaluate(SHYOV), f'{W} {tier} : badge, pastille et nom du shiny sans chevauchement')
            chk(pg.evaluate(FIT), f'{W} {tier} : tout tient sans défiler ({N[tier]} cartes)')
            chk(pg.is_disabled('#pkOk') and pg.evaluate(OVER) == [], f'{W} {tier} : « Suivant » grisé, pas de débordement {pg.evaluate(OVER)}')
            if W in (390, 320, 412): pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_{tier}_{W}.png'))
        # toucher pendant la vidéo d'un premier tirage : rien ne se passe, elle va jusqu'au bout (22/12)
        for k in range(3):
            startOpen(pg, 'epl'); pg.wait_for_timeout(300)
            pg.mouse.click(W // 2, H // 2 + (k - 1) * 120); pg.wait_for_timeout(120)
            pg.keyboard.press('Escape'); pg.keyboard.press('Space')
            chk(pg.evaluate('window.__nzIvRev==null') and pg.evaluate(ANIM) and not pg.evaluate("document.querySelector('.ivv video').paused"), f'{W} toucher {k} : premier tirage, la vidéo continue')
            endanim(pg); rev = pg.evaluate('window.__nzIvRev'); chk(rev is not None and rev > IVV['epl'] - .6, f'{W} toucher {k} : vidéo vue en entier ({rev})')
            chk(pg.is_visible('#ov') and pg.locator('#pkOk').count() == 1, f'{W} toucher {k} : fenêtre toujours ouverte')
            chk(pg.locator('#ovBody .cw[aria-pressed=true]').count() == 0 and pg.evaluate(VIS), f'{W} toucher {k} : aucun champion choisi, cartes visibles')
            chk(pg.evaluate("document.querySelector('.ivv video').paused"), f'{W} toucher {k} : son de la vidéo coupé')
        # le 1er starter choisi : la vidéo s'en va, la suivante démarre
        startOpen(pg, 'nor'); endanim(pg); pg.click('#ovBody .cw >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(450)
        chk(pg.locator('.ivv').count() == 1 and pg.evaluate(VID), f'{W} 2e starter : une seule vidéo, relancée')
        endanim(pg); pg.click('#ovBody .cw >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(450)
        chk(pg.locator('.ivv').count() == 0 and pg.locator('#duoGo').count() == 1, f'{W} « Ta cordée » : vidéo retirée')
        chk(not errs, f'{W} erreurs : {errs[:3]}')
        ctx.close()

    # ---------- 3) vraie vitesse : durées, cartes en alternance, toucher pendant l'arrivée des cartes ----------
    ctx, pg, errs = newctx(b, 390, 844, fast=False, sfx=True)
    for tier in ('nor', 'med', 'epi', 'leg', 'epl', 'bt4', 'btl'):
        pg.evaluate('window.__nzSnd=[]'); startOpen(pg, tier); t0 = time.time()
        while pg.evaluate('window.__nzIvRev==null||document.getElementById("ovBody").classList.contains("ivon")') and time.time() - t0 < 20: pg.wait_for_timeout(30)
        tr = time.time() - t0
        K = pg.evaluate("""[...document.querySelectorAll('#ovBody .cw')].map(e=>{const a=e.getAnimations().find(x=>!(x instanceof CSSAnimation||x instanceof CSSTransition));if(!a)return null;const k=a.effect.getKeyframes()[0].transform,t=a.effect.getTiming();return [parseFloat(k.split('(')[1]),t.delay,t.duration]})""")
        ok_k = all(K) and all((x[0] < 0) == (i % 2 == 0) for i, x in enumerate(K)) and all(abs(K[i + 1][1] - K[i][1] - 280) < 1 for i in range(len(K) - 1)) and all(abs(x[2] - 500) < 1 for x in K)
        chk(ok_k, f'{tier} : cartes en alternance gauche/droite, 0,5 s, décalage 0,28 s {K}')
        if tier == 'epi':
            pg.wait_for_timeout(560); pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_arrivee_1.png'))
            pg.wait_for_timeout(330); pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_arrivee_2.png'))
        while pg.evaluate(ANIM) and time.time() - t0 < 25: pg.wait_for_timeout(30)
        d = time.time() - t0
        chk(IVV[tier] - .4 <= tr <= IVV[tier] + 1.6 and d - tr < 2.6, f'durée {tier} : éclair à {tr:.1f} s, fin à {d:.1f} s (vidéo {IVV[tier]} s)')
        got = [x[0] for x in pg.evaluate('window.__nzSnd')]
        chk(got.count('card') == N[tier] and f'inv:video-{tier}' in got and 'inv:eclair' in got and (('inv:shycard' in got) == (tier in ('leg', 'epl'))), f'sons {tier} : vidéo, éclair, {N[tier]} sons de carte ({got})')
        v = pg.evaluate("(()=>{const v=document.querySelector('.ivv video');return [v.muted,v.volume]})()")
        chk(not v[0] and v[1] > .5, f'{tier} : son de la vidéo actif ({v})')
    # toucher pendant l'arrivée des cartes : tout se pose d'un coup
    startOpen(pg, 'nor'); t0 = time.time()
    while pg.evaluate('window.__nzIvRev==null') and time.time() - t0 < 12: pg.wait_for_timeout(20)
    pg.wait_for_timeout(250); pg.mouse.click(195, 400); pg.wait_for_timeout(80)
    chk(not pg.evaluate(ANIM) and pg.evaluate(VIS) and pg.locator('#ovBody .cw[aria-pressed=true]').count() == 0 and pg.locator('.ivtr,.ivsp').count() == 0, 'toucher pendant l\'arrivée : cartes posées, rien choisi')
    chk(not errs, f'vraie vitesse : erreurs {errs[:3]}')
    ctx.close()
    ctx, pg, errs = newctx(b, 390, 844, sfx=False); startOpen(pg, 'leg'); pg.wait_for_timeout(300)
    chk(pg.evaluate("document.querySelector('.ivv video').muted"), 'effets coupés : vidéo muette'); endanim(pg)
    chk(not [x for x in pg.evaluate('window.__nzSnd') if x[0] in ('card', 'inv:shycard')], 'effets coupés : pas de son de carte')
    ctx.close()

    # ---------- 4) shiny au starter : build puis skin au choix, notification, build à volonté ----------
    for W, H in ((390, 844), (320, 568)):
        ctx, pg, errs = newctx(b, W, H)
        startOpen(pg, 'leg'); endanim(pg)
        c = pg.get_attribute('#ovBody .cw.shiny', 'data-c')
        pg.click('#ovBody .cw.shiny'); pg.click('#pkOk'); pg.wait_for_timeout(300)
        chk(pg.locator('.ivv').count() == 0, f'{W} build shiny : vidéo retirée')
        bl = pg.locator('.brw').all_inner_texts(); exp = pg.evaluate("c=>__nzInvT.builds(c)", c)
        chk([x.strip() for x in bl] == exp, f'{W} shiny {c} : builds proposés {bl} / {exp}')
        chk('Shiny' in pg.inner_text('#ovBody h2') and pg.is_disabled('#shOk'), f'{W} écran du build shiny : titre, bouton grisé')
        pg.mouse.click(5, 5); pg.wait_for_timeout(200); chk(pg.locator('#shOk').count() == 1, f'{W} build shiny : ne se ferme pas d\'un toucher à côté')
        pick = exp[-1]; pg.click(f'.brw[data-b="{pick}"]'); pg.click('#shOk'); pg.wait_for_timeout(300)
        pg.wait_for_selector('#shSk'); sk = pg.evaluate(f"fetch('skins.json').then(r=>r.json()).then(j=>j['{c}'])")
        chk(pg.locator('.sgrid .st').count() == len(sk) and 'Skin de' in pg.inner_text('#ovBody h2') and 'Shiny' in pg.inner_text('#ovBody h2'), f'{W} skin shiny : galerie de ses {len(sk)} skins')
        chk(pg.inner_text('#shSk').strip() == 'Garder Classique' and pg.locator('.sgrid .st.on[data-n="0"]').count() == 1, f'{W} skin shiny : Classique par défaut')
        pg.mouse.click(5, 5); pg.wait_for_timeout(200); chk(pg.locator('#shSk').count() == 1 and pg.locator('#ovBody .fhead button').count() == 0, f'{W} skin shiny : ne se ferme pas (ni toucher à côté, ni bouton)')
        n_sk = sk[-1][0] if len(sk) > 1 else 0
        pg.click(f'.sgrid .st[data-n="{n_sk}"]'); pg.wait_for_timeout(150)
        chk(pg.inner_text('#shSk').strip() == ('Porter ce skin' if n_sk else 'Garder Classique'), f'{W} skin shiny : bouton « Porter ce skin »')
        if W == 390: pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_skin_shiny.png'))
        pg.click('#shSk'); pg.wait_for_timeout(500)
        chk('2e starter' in pg.inner_text('#ovBody h2') and pg.locator('#ovBody .stp img.shy').count() == 1, f'{W} 2e écran : rappel du 1er starter en shiny')
        if n_sk: chk(f'{c}_{n_sk}.webp' in pg.get_attribute('#ovBody .stp img', 'src'), f'{W} 2e écran : rappel avec le skin choisi')
        endanim(pg); pg.click('#ovBody .cw:not(.shiny) >> nth=0'); pg.click('#pkOk'); pg.wait_for_timeout(500)
        chk(pg.locator('.duo2 .med img.shy').count() == 1 and 'Shiny' in pg.inner_text('.duo2'), f'{W} « Ta cordée » : shiny marqué')
        if n_sk: chk(pg.locator(f'.duo2 img[src*="{c}_{n_sk}.webp"]').count() == 1, f'{W} « Ta cordée » : skin du shiny')
        if W == 390: pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_cordee.png'))
        pg.click('#duoGo'); pg.wait_for_timeout(700); r = st(pg)
        chk(r.get('shiny') == {c: 1} and r['build'][c] == pick and (r.get('skin') or {}).get(c, 0) == n_sk, f'{W} run : shiny, build et skin gardés {r.get("shiny")} {r["build"]} {r.get("skin")}')
        chk(pg.locator('.shynote').count() == 1 and pg.evaluate(f"document.querySelector('.shynote').textContent.includes(__nzInvT.nm('{c}'))") and 'Shiny' in pg.inner_text('.shynote'), f'{W} notification du shiny affichée')
        q = pg.locator('.shynote').bounding_box(); chk(q and q['x'] >= 0 and q['x'] + q['width'] <= W + 1 and q['y'] >= 0, f'{W} notification dans l\'écran {q}')
        if W == 390: pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_notification.png'))
        pg.wait_for_timeout(4700); chk(pg.locator('.shynote').count() == 0, f'{W} notification repartie')
        # build à volonté dès l'arrivée (0 victoire)
        pg.click('.fb[data-p="team"]'); pg.wait_for_timeout(400); pg.click(f'.tlist .cw[data-c="{c}"]'); pg.wait_for_timeout(400)
        chk(pg.locator('.frow[data-k=build].lock').count() == 0, f'{W} fiche du shiny : build déverrouillé à 0 victoire')
        for k in range(2):
            pg.click('.frow[data-k=build]'); pg.wait_for_timeout(300)
            chk('volonté' in pg.inner_text('#ovBody h2'), f'{W} build du shiny : « à volonté » ({pg.inner_text("#ovBody h2")!r})')
            nb = pg.get_attribute('.brw:not(.now) >> nth=0', 'data-b'); pg.click(f'.brw[data-b="{nb}"]'); pg.click('#bOk'); pg.wait_for_timeout(400)
            r = st(pg); chk(r['build'][c] == nb and not (r.get('bchg') or {}).get(c), f'{W} build du shiny changé ({k + 1}) sans compter de changement')
        o = [x for x in r['team'] if x != c][0]; pg.click('#fBack'); pg.wait_for_timeout(300); pg.click(f'.tlist .cw[data-c="{o}"]'); pg.wait_for_timeout(300)
        chk(pg.locator('.frow[data-k=build].lock').count() == 1, f'{W} l\'autre starter garde le verrou des paliers')
        chk(not errs, f'{W} shiny : erreurs {errs[:3]}')
        ctx.close()
    # shiny partout ensuite (cadre, légende, montagne, Panthéon)
    ctx, pg, errs = newctx(b, 390, 844)
    r = mk(7, team=('Ahri', 'Garen')); r['shiny'] = {'Ahri': 1}; r['log'] = [{'c': 'Ahri', 'r': 'V', 't': 'x', 'h': i, 'sk': 0} for i in range(7, 0, -1)]; r['wins'] = 7; r['caps'] = 2; put(pg, r)
    pg.click('.fb[data-p="team"]'); pg.wait_for_timeout(400)
    bgc = pg.evaluate("getComputedStyle(document.querySelector('.tlist .cw[data-c=\"Ahri\"]')).backgroundImage")
    chk('255, 179, 71' in bgc, f'shiny + légende : cadre orange ({bgc[:80]})')
    pg.evaluate("close()"); pg.wait_for_timeout(200)
    chk(pg.locator('.med img.shy').count() >= 1, 'montagne : médaillon shiny')
    pg.evaluate("archive('fall')"); pg.evaluate(f"openRun({r['n']})"); pg.wait_for_timeout(500)
    chk('Shiny : Ahri' in pg.inner_text('#ovBody') and pg.locator('.rteam .med img.shy').count() == 1, 'Panthéon : moment fort et cordée avec le shiny')
    chk(not errs, f'shiny partout : erreurs {errs[:3]}'); ctx.close()

    # ---------- 5) captures : raretés, shiny, pactes, relance, rechargement ----------
    for W, H in ((390, 844), (360, 740)):
        ctx, pg, errs = newctx(b, W, H)
        for tier in ('epi', 'med', 'leg', 'bt4', 'btl', 'epl', 'nor'):
            pg.vids.clear(); put(pg, mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0), tier); win(pg)
            chk(pg.locator('#cpOk').count() == 1 and pg.evaluate(VID) and f'inv16b-{tier}.webm' in pg.vids, f'{W} capture {tier} : vidéo au round gagné')
            endanim(pg); chk(pg.locator('#ovBody .cw').count() == N[tier] and pg.evaluate(VIS) and pg.evaluate(GOLD) and pg.evaluate(FIT), f'{W} capture {tier} : {N[tier]} champions dorés, sans défiler')
            tag = ' '.join(pg.inner_text('#ovBody').split()); chk(not any(x in tag for x in ('Épique', 'Légendaire', 'Médiocre', 'champions')), f'{W} capture {tier} : pas de bandeau ({tag[:60]!r})')
            if W == 390 and tier in ('epi', 'epl'): pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_capture_{tier}.png'))
        # shiny capturé : build, skin, notification
        put(pg, mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0), 'leg'); win(pg); endanim(pg)
        c = pg.get_attribute('#ovBody .cw.shiny', 'data-c'); pg.click('#ovBody .cw.shiny'); pg.click('#cpOk'); pg.wait_for_timeout(300)
        chk(pg.locator('#shOk').count() == 1, f'{W} capture shiny : choix du build'); bsel = pg.get_attribute('.brw >> nth=0', 'data-b'); pg.click('.brw >> nth=0'); pg.click('#shOk')
        pg.wait_for_selector('#shSk'); n_sk = int(pg.get_attribute('.sgrid .st >> nth=-1', 'data-n')); pg.click('.sgrid .st >> nth=-1'); pg.click('#shSk'); pg.wait_for_timeout(500)
        r = st(pg); chk(r.get('shiny', {}).get(c) == 1 and r['build'][c] == bsel and (r.get('skin') or {}).get(c, 0) == n_sk and c in r['team'] and r['log'][0].get('shy') == 1 and not r.get('inv'), f'{W} capture shiny : gardé ({r.get("shiny")}, {r["build"].get(c)}, skin {(r.get("skin") or {}).get(c)})')
        chk('Capture réussie' in pg.inner_text('#ovBody') and pg.locator('.shynote').count() == 1 and 'rejoint ta cordée' in pg.inner_text('.shynote'), f'{W} capture shiny : « Capture réussie » + notification')
        if W == 390: pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_capture_shiny.png'))
        # shiny envoyé au camp (équipe pleine)
        put(pg, mk(2, team=('Ahri', 'Garen', 'Lux', 'Jinx', 'Zed'), caps=0), 'leg'); win(pg); endanim(pg)
        pg.click('#ovBody .cw.shiny'); pg.click('#cpOk'); pg.wait_for_timeout(300); pg.click('.brw >> nth=0'); pg.click('#shOk'); pg.wait_for_selector('#shSk'); pg.click('#shSk'); pg.wait_for_timeout(500)
        chk(pg.locator('.shynote').count() == 1 and 'camp de base' in pg.inner_text('.shynote'), f'{W} shiny au camp : notification « t\'attend au camp de base »')
        # relance : nouveau tirage + nouvelle vidéo
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['rerolls'] = 1; put(pg, r, 'nor'); win(pg); endanim(pg)
        pg.evaluate("window.__nzInv='epi'"); pg.vids.clear(); pg.click('#cpRe'); pg.wait_for_timeout(250)
        chk(pg.evaluate(VID) and pg.locator('.ivv').count() == 1 and pg.evaluate('window.__nzIvLast') == 'epi', f'{W} relance : nouvelle vidéo (épique)'); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 4 and pg.locator('#cpRe').count() == 0, f'{W} relance : nouveau tirage (épique, 4) et plus de relance')
        # rechargement pendant le choix : mêmes cartes, pas de vidéo, pas de bandeau
        r = st(pg); offer = r['offer']; pg.vids.clear(); pg.reload(); pg.wait_for_timeout(900)
        chk(pg.locator('#cpOk').count() == 1 and not pg.evaluate(ANIM) and pg.locator('.ivv').count() == 0 and not pg.vids and [pg.get_attribute(f'#ovBody .cw >> nth={k}', 'data-c') for k in range(4)] == offer, f'{W} rechargement : mêmes 4 champions, sans vidéo')
        chk(pg.evaluate(VIS) and pg.evaluate(FIT) and pg.evaluate(GOLD) and 'Épique' not in pg.inner_text('#ovBody'), f'{W} rechargement : cartes dorées, sans bandeau, sans défiler')
        # rechargement pendant la vidéo : choix gardé, pas de vidéo rejouée
        put(pg, mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0), 'epl'); win(pg); pg.wait_for_timeout(400); offer = st(pg)['offer']; pg.vids.clear(); pg.reload(); pg.wait_for_timeout(900)
        chk(pg.locator('#cpOk').count() == 1 and pg.locator('.ivv').count() == 0 and [pg.get_attribute(f'#ovBody .cw >> nth={k}', 'data-c') for k in range(4)] == offer and pg.locator('#ovBody .cw.shiny').count() == 1, f'{W} rechargement pendant la vidéo : mêmes cartes, shiny gardé, sans vidéo')
        # pacte « Capture maigre »
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['maigre'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 2 and st(pg)['inv']['t'] == 'med' and 'champions' not in pg.inner_text('#ovBody'), f'{W} pacte Capture maigre : médiocre, 2 champions, sans bandeau')
        chk(st(pg).get('ivM') == 1 and 'maigre' not in st(pg), f'{W} maigre noté pour les relances')
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer4'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 4 and st(pg)['inv']['t'] in ('epi', 'epl'), f'{W} Large choix : épique garanti ({st(pg)["inv"]["t"]})')
        r = mk(2, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer4'] = 1; r['maigre'] = 1; put(pg, r); win(pg); endanim(pg)
        chk(pg.locator('#ovBody .cw').count() == 3, f'{W} maigre + large : 3 champions')
        pg.click('#ovBody .cw >> nth=0'); pg.click('#cpOk'); pg.wait_for_timeout(500); r = st(pg)
        chk(not any(k in r for k in ('inv', 'ivM', 'offer', 'offer4')) and pg.locator('.ivv').count() == 0, f'{W} après capture : plus de reste, vidéo retirée')
        # ancienne sauvegarde avec une offre en cours (sans rareté)
        r = mk(3, team=('Ahri', 'Garen', 'Lux'), caps=0); r['offer'] = ['Jinx', 'Zed', 'Vi']; r['offerB'] = {'Jinx': 'AP', 'Zed': 'AD', 'Vi': 'Tank'}; put(pg, r); pg.wait_for_timeout(400)
        if pg.locator('#cpOk').count() == 0: pg.evaluate('capture()'); pg.wait_for_timeout(300)
        chk(pg.locator('#cpOk').count() == 1 and not pg.evaluate(ANIM) and pg.locator('#ovBody .cw').count() == 3 and pg.evaluate(VIS), f'{W} ancienne offre : affichée telle quelle, sans vidéo')
        chk(not errs, f'{W} captures : erreurs {errs[:3]}')
        ctx.close()

    # ---------- 5 bis) relance : sa vidéo se passe d'un toucher ou d'une touche ; premier tirage d'une capture : non ----------
    for W, H, how in ((390, 844, 'tap'), (1440, 900, 'tap'), (1440, 900, 'Space'), (1440, 900, 'Escape')):
        ctx, pg, errs = newctx(b, W, H)
        def act(): pg.mouse.click(W // 2, H // 2) if how == 'tap' else pg.keyboard.press(how)
        run = {'f2': 1, 'start': 'x', 'team': ['Ahri', 'Garen'], 'dead': [], 'active': 'Ahri', 'wins': 3, 'losses': 0, 'caps': 0, 'camps': [], 'reserve': [], 'log': [{'c': 'Ahri', 'r': 'V', 't': 'x', 'h': 3 - k} for k in range(3)], 'rerolls': 2, 'top1': 0, 'build': {'Ahri': 'AP', 'Garen': 'Tank'}}
        pg.evaluate("r=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}));localStorage.setItem('__inv','epl')}", run); pg.reload(); pg.wait_for_timeout(500)
        pg.evaluate("window.__nzInv='epl';window.__nzIvRev=null")
        if pg.locator('#cpOk').count() == 0: pg.evaluate('capture()')
        pg.wait_for_timeout(300); act(); pg.wait_for_timeout(100); chk(pg.evaluate(ANIM) and pg.locator('#cpOk').count() == 1, f'{W} {how} capture : premier tirage, impossible à passer'); endanim(pg)
        if W > 1000: pg.click('#cpOk'); pg.wait_for_function("document.getElementById('cpOk').textContent==='Choisis un champion'")
        for k in range(2):
            pg.evaluate('window.__nzIvRev=null'); pg.click('#cpRe'); pg.wait_for_timeout(300); act(); pg.wait_for_timeout(120); rev = pg.evaluate('window.__nzIvRev')
            chk(rev is not None and rev < IVV['epl'] - 2, f'{W} {how} relance {k + 1} : vidéo passée ({rev})'); pg.wait_for_timeout(700)
            chk(not pg.evaluate(ANIM) and pg.locator('#cpOk').count() == 1 and pg.locator('#ovBody .cw[aria-pressed=true]').count() == 0, f'{W} {how} relance {k + 1} : cartes en place, rien choisi')
            chk(pg.evaluate("document.querySelector('.ivv video').paused"), f'{W} {how} relance {k + 1} : son de la vidéo coupé')
            if W > 1000: pg.click('#cpOk'); pg.wait_for_function("document.getElementById('cpOk').textContent==='Choisis un champion'")
        chk(not errs, f'{W} {how} relance : erreurs {errs[:3]}'); ctx.close()

    # ---------- 6) PC ----------
    for W, H in ((1440, 900), (1920, 1080), (1280, 720)):
        ctx, pg, errs = newctx(b, W, H)
        startOpen(pg, 'epl'); pg.wait_for_timeout(300); chk(pg.evaluate(VID), f'{W} PC : vidéo')
        q = pg.locator('.ivv video').bounding_box(); chk(q and q['height'] >= H - 1 and abs(q['x'] + q['width'] / 2 - W / 2) < 2, f'{W} PC : vidéo centrée, toute la hauteur {q}')
        if W == 1440: pg.screenshot(path=os.path.join(srv.SHOTS, 'invocation_pc_video.png'))
        pg.keyboard.press('Space'); pg.wait_for_timeout(100); chk(pg.evaluate(ANIM) and pg.evaluate('window.__nzIvRev==null'), f'{W} PC : Espace ne passe pas un premier tirage')
        endanim(pg); chk(pg.is_visible('#ov') and pg.locator('#pkOk').count() == 1, f'{W} PC : écran de choix à la fin')
        chk(pg.locator('#ovBody .fc.dn').count() == 4, f'{W} PC : 4 cartes face cachée'); pg.wait_for_timeout(200); pg.click('#pkOk'); pg.wait_for_function("document.getElementById('pkOk').textContent==='Choisis un champion'"); pg.mouse.move(1, 1); pg.wait_for_timeout(600)
        ys = [round(pg.locator(f'#ovBody .cw >> nth={k}').bounding_box()['y']) for k in range(4)]
        chk(len(set(ys)) == 1 and pg.evaluate(OVER) == [] and pg.evaluate(GOLD) and pg.evaluate(SHYOV) and pg.evaluate(NAMES), f'{W} PC : 4 cartes dorées côte à côte, shiny lisible {ys}')
        pg.screenshot(path=os.path.join(srv.SHOTS, f'invocation_pc_{W}.png'))
        startOpen(pg, 'leg'); pg.wait_for_timeout(300); pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
        chk(pg.evaluate(ANIM) and pg.locator('#pkOk').count() == 1 and pg.is_visible('#ov') and pg.locator('#oBody,.opts').count() == 0, f'{W} PC : Échap ne passe pas la vidéo et n\'ouvre pas les Options')
        chk(not errs, f'{W} PC : erreurs {errs[:3]}')
        ctx.close()

    # ---------- 7) animations réduites ; vidéo absente (hors connexion sans cache) ----------
    ctx, pg, errs = newctx(b, 390, 844, rm=True)
    pg.vids.clear(); startOpen(pg, 'epl'); pg.wait_for_timeout(300)
    chk(not pg.evaluate(ANIM) and pg.locator('.ivv').count() == 0 and not pg.vids and pg.locator('#ovBody .cw').count() == 4 and pg.locator('#ovBody .cw.shiny').count() == 1 and pg.evaluate(VIS), 'animations réduites : pas de vidéo, écran direct, rareté et shiny gardés')
    ctx.close()
    ctx, pg, errs = newctx(b, 390, 844)
    ctx.route('**/vid/*', lambda r: r.abort())
    startOpen(pg, 'epi'); t0 = time.time(); endanim(pg, 6)
    chk(time.time() - t0 < 2.5 and pg.locator('#ovBody .cw').count() == 4 and pg.evaluate(VIS), f'vidéo absente : cartes affichées tout de suite ({time.time() - t0:.1f} s)')
    chk(not errs, f'vidéo absente : erreurs {errs[:3]}'); ctx.close()
    b.close()
print(f'{ok} vérifs OK, {fail} échec(s)')
