# Skin choisi partout : vignette du skin sur la montagne, le Journal, le cimetière, le choix du champion, le camp,
# les fenêtres, le Panthéon (liste, fiche, souvenir, Rejouer) ; skin figé par game (sk), anciennes games = skin actuel,
# capture = Classique, portrait de base en secours hors connexion
import json, os
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
SKK, PK = 'nuzlocke-arena-v2', 'nuzlocke-arena-pantheon'
SKIN = {'Ahri': 3, 'Jinx': 4, 'Lux': 6, 'Thresh': 3, 'Garen': 5, 'Fiddlesticks': 2, 'Yasuo': 2}
ddk = lambda c: 'FiddleSticks' if c == 'Fiddlesticks' else c
def exp(c, n): return f'skins/t/{c}_{n}.webp' if n else f'img/{c}.webp'
def skr(r, c, l=None):
    if l and l['r'] == 'C': return 0
    if l and 'sk' in l: return l['sk']
    return (r.get('skin') or {}).get(c, 0)
# journal dans l'ordre chronologique (le jeu stocke du plus récent au plus ancien)
G = [(1, 'Ahri', 'V', None), (2, 'Garen', 'V', None), (3, 'Jinx', 'D', None), (3, 'Lux', 'C', None),
     (4, 'Ahri', 'V', 4), (5, 'Lux', 'V', 0), (6, 'Ahri', 'V', 4), (6, 'Thresh', 'C', None), (7, 'Fiddlesticks', 'V', 2),
     (8, 'Jinx', 'V', 4), (9, 'Thresh', 'V', 3), (9, 'Fiddlesticks', 'C', None), (10, 'Ahri', 'V', 3), (11, 'Lux', 'V', 6),
     (12, 'Garen', 'D', 5), (12, 'Annie', 'C', None), (13, 'Ahri', 'V', 3), (14, 'Jinx', 'V', 4), (14, 'Fiddlesticks', 'P', 2), (15, 'Thresh', 'V', 3), (15, 'Yasuo', 'C', None)]
def mklog():
    out = []
    for h, c, t, sk in G:
        e = {'c': c, 'r': t, 't': 'x', 'h': h}
        if sk is not None: e['sk'] = sk
        out.append(e)
    return out[::-1]
def mkrun():
    return {'n': 1, 'start': 'x', 'team': ['Ahri', 'Jinx', 'Lux', 'Thresh'], 'dead': [{'c': 'Garen', 'h': 12}],
            'left': [{'c': 'Fiddlesticks', 't': 'x', 'h': 14}], 'active': 'Ahri', 'wins': 13, 'losses': 2, 'caps': 5,
            'camps': [10], 'reserve': [], 'log': mklog(), 'rerolls': 0, 'top1': 0,
            'build': {c: 'AP' for c in SKIN}, 'skin': dict(SKIN)}
def put(pg, run=None, pan=None):
    pg.evaluate("([k,v,pk,p])=>{localStorage.clear();localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}');if(v)localStorage.setItem(k,JSON.stringify({run:v}));else localStorage.setItem(k,JSON.stringify({}));if(p)localStorage.setItem(pk,JSON.stringify(p))}", [SKK, run, PK, pan])
    pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
def srcs(pg, sel): return pg.evaluate("s=>[...document.querySelectorAll(s)].map(i=>i.getAttribute('src'))", sel)
def loaded(pg, sel): return pg.evaluate("s=>Promise.all([...document.querySelectorAll(s)].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r;setTimeout(r,4000)}))).then(()=>[...document.querySelectorAll(s)].every(i=>i.naturalWidth>0))", sel)
def run(pg): return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((390, 844), (360, 640)):
        tag = f'{W}'
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
        pg.goto(URL); pg.wait_for_timeout(400)
        R = mkrun(); put(pg, R)
        # ---------- montagne ----------
        for h, c, t, sk in G:
            if t not in 'VD': continue
            l = next(x for x in R['log'] if x['h'] == h and x['r'] in 'VD')
            s = srcs(pg, f'#mtnIn .nd[data-g="{h}"] img')
            chk(len(s) == 1 and s[0].endswith(exp(c, skr(R, c, l))), f'{tag} montagne game {h} {c} : {s} attendu {exp(c, skr(R, c, l))}')
        chk(srcs(pg, '#mtnIn .nd[data-g="1"] img')[0].endswith('skins/t/Ahri_3.webp'), f'{tag} ancienne game sans skin noté = skin actuel')
        chk(srcs(pg, '#mtnIn .nd[data-g="5"] img')[0].endswith('img/Lux.webp'), f'{tag} game jouée en Classique = portrait de base')
        cp = srcs(pg, '#mtnIn .cpx img')
        chk(len(cp) == 5 and all(s.startswith('img/') for s in cp), f'{tag} pastilles de capture en Classique {cp}')
        chk(loaded(pg, '#mtnIn .nd img'), f'{tag} vignettes de la montagne chargées')
        st = pg.evaluate("()=>{const i=document.querySelector('#mtnIn .nd img.skt');const c=getComputedStyle(i);return [c.transform,c.opacity,c.objectFit,i.className]}")
        chk(st[0] == 'none' and st[1] == '1' and st[2] == 'cover' and 'skl' in st[3], f'{tag} vignette : pas de zoom, apparue en fondu {st}')
        st = pg.evaluate("()=>{const d=document.createElement('div');const i=document.createElement('img');i.className='skt';document.body.appendChild(i);const o=getComputedStyle(i).opacity;i.remove();return o}")
        chk(st == '0', f'{tag} vignette invisible tant qu\'elle n\'est pas chargée ({st})')
        b0 = pg.evaluate("()=>{const i=document.querySelector('#mtnIn .nd:not(.skn) img:not(.skt)');return i?getComputedStyle(i).transform:''}")
        chk(b0 not in ('none', ''), f'{tag} portrait de base garde son zoom ({b0})')
        lost = pg.evaluate("getComputedStyle(document.querySelector('#mtnIn .nd.lost img')).filter")
        chk('grayscale' in lost, f'{tag} défaite toujours grisée avec la vignette ({lost})')
        # ---------- Équipe : illustration du skin (déjà en place) ----------
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300)
        for c in R['team']:
            chk(f'skins/p/{c}_{SKIN[c]}.webp' in pg.locator(f'.cw[data-c={c}] .cd').get_attribute('style'), f'{tag} Équipe {c} en skin')
        pg.click('.thead .close') if pg.locator('.thead .close').count() else None
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        # ---------- Journal : carnet + cimetière ----------
        pg.click('.fb[data-p=journal]'); pg.wait_for_timeout(400)
        s = srcs(pg, '.log li .med img')
        want = [exp(l['c'], skr(R, l['c'], l)) for l in R['log']]
        chk(len(s) == len(want) and all(a.endswith(w) for a, w in zip(s, want)), f'{tag} carnet du Journal : skin de chaque ligne')
        pg.click('[data-t=grave]'); pg.wait_for_timeout(300)
        s = srcs(pg, '.tomb .med img')
        chk(len(s) == 2 and s[0].endswith('skins/t/Garen_5.webp') and s[1].endswith('skins/t/Fiddlesticks_2.webp'), f'{tag} cimetière + partis en skin {s}')
        chk(loaded(pg, '.tomb .med img'), f'{tag} vignettes du cimetière chargées (FiddleSticks)')
        pg.click('.sheet .close'); pg.wait_for_timeout(300)
        # ---------- choix du champion joué ----------
        pg.click('#cur'); pg.wait_for_timeout(400)
        s = pg.evaluate("[...document.querySelectorAll('.pk:not(.cw)')].map(b=>[b.dataset.c,b.querySelector('.med img').getAttribute('src')])")
        chk(len(s) == 4 and all(src.endswith(exp(c, SKIN[c])) for c, src in s), f'{tag} choix du champion en skin {s}')
        if W == 390: pg.screenshot(path=srv.SHOTS + '/sp_choix.png')
        # nouvelle game : skin noté
        pg.locator('.pk[data-c=Jinx]').click(); pg.click('#gW'); pg.wait_for_timeout(500)
        for lbl in ['Continuer', 'Compris']:
            if pg.locator(f'#ovBody button:has-text("{lbl}")').count(): pg.locator(f'#ovBody button:has-text("{lbl}")').click(); pg.wait_for_timeout(300)
        r = run(pg); e = r['log'][0]
        chk(e['r'] == 'V' and e['c'] == 'Jinx' and e.get('sk') == 4, f'{tag} victoire : skin porté noté {e}')
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        chk(srcs(pg, '#mtnIn .nd[data-g="16"] img')[0].endswith('skins/t/Jinx_4.webp'), f'{tag} médaillon de la nouvelle game en skin')
        # changer le skin d'Ahri : le passé noté reste, les anciennes games sans note suivent
        pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); pg.locator('.cw[data-c=Ahri]').click(); pg.wait_for_timeout(300)
        pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('nuzlocke-arena-v2'));s.run.skin.Ahri=7;localStorage.setItem('nuzlocke-arena-v2',JSON.stringify(s))}")
        pg.click('#fClose') if pg.locator('#fClose').count() else None
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)"); pg.wait_for_timeout(200)
        pg.reload(); pg.wait_for_timeout(600); pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        chk(srcs(pg, '#mtnIn .nd[data-g="10"] img')[0].endswith('skins/t/Ahri_3.webp') and srcs(pg, '#mtnIn .nd[data-g="4"] img')[0].endswith('skins/t/Ahri_4.webp'), f'{tag} changement de skin : games passées figées')
        chk(srcs(pg, '#mtnIn .nd[data-g="1"] img')[0].endswith('skins/t/Ahri_7.webp'), f'{tag} changement de skin : ancienne game sans note = nouveau skin actuel')
        # défaite : fenêtre de chute avec le skin, puis la game notée
        pg.click('#cur'); pg.wait_for_timeout(300); pg.locator('.pk[data-c=Lux]').click(); pg.click('#gL'); pg.wait_for_timeout(400)
        if pg.locator('button:has-text("Oui, défaite")').count(): pg.locator('button:has-text("Oui, défaite")').click(); pg.wait_for_timeout(500)
        s = srcs(pg, '#ovBody .med img')
        chk(len(s) >= 1 and s[0].endswith('skins/t/Lux_6.webp'), f'{tag} fenêtre de chute en skin {s}')
        if W == 390: pg.wait_for_timeout(400); pg.screenshot(path=srv.SHOTS + '/sp_chute.png')
        r = run(pg); e = next(x for x in r['log'] if x['r'] == 'D')
        chk(e['c'] == 'Lux' and e.get('sk') == 6, f'{tag} défaite : skin noté {e}')
        # ---------- hors connexion : portrait de base ----------
        ctx.route('**/skins/t/Jinx_4.webp', lambda rt: rt.fulfill(status=404, body=''))
        put(pg, mkrun()); pg.wait_for_timeout(600)
        s = srcs(pg, '#mtnIn .nd[data-g="8"] img')
        chk(s[0].endswith('img/Jinx.webp') and loaded(pg, '#mtnIn .nd[data-g="8"] img'), f'{tag} image du skin introuvable : portrait de base {s}')
        cl = pg.evaluate("document.querySelector('#mtnIn .nd[data-g=\"8\"] img').className")
        chk('skt' not in cl, f'{tag} secours : classe vignette retirée ({cl!r})')
        ctx.unroute('**/skins/t/Jinx_4.webp')
        # ---------- camp ----------
        C = mkrun(); C['reserve'] = ['Yasuo']; C['wins'] = 18; C['losses'] = 2; C['caps'] = 6
        C['log'] = [{'c': 'Thresh', 'r': 'V', 't': 'x', 'h': h, 'sk': 3} for h in range(20, 15, -1)] + C['log']
        C['log'].insert(2, {'c': 'Zed', 'r': 'C', 't': 'x', 'h': 18})
        put(pg, C); pg.wait_for_timeout(300)
        pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
        if pg.locator('#cur').count(): pg.click('#cur'); pg.wait_for_timeout(600)
        if not pg.locator('.camp .cm').count(): pg.reload(); pg.wait_for_timeout(900)
        s = srcs(pg, '.camp .cm img')
        chk(len(s) >= 5 and all('skins/t/' in x for x in s), f'{tag} camp : cordée et réserve en skin {s}')
        chk(any(x.endswith('skins/t/Yasuo_2.webp') for x in s), f'{tag} camp : réserve en skin')
        chk(loaded(pg, '.cm img'), f'{tag} camp : vignettes chargées')
        if W == 390: pg.wait_for_timeout(500); pg.screenshot(path=srv.SHOTS + '/sp_camp.png')
        # ---------- Panthéon ----------
        A = mkrun(); A['archived'] = 1
        put(pg, None, {'next': 2, 'runs': [{'n': 1, 'st': 'fall', 'end': 'x', 'r': A}]})
        pg.click('#panHome')
        pg.wait_for_timeout(300)
        if pg.locator('[data-t=pan]').count(): pg.click('[data-t=pan]'); pg.wait_for_timeout(300)
        s = srcs(pg, '.prow .pteam img')
        chk(len(s) == 5 and all('skins/t/' in x for x in s), f'{tag} liste du Panthéon : équipe en skin {s}')
        pg.click('.prow[data-n="1"]'); pg.wait_for_timeout(500)
        s = srcs(pg, '.rf .pil .med img')
        chk(len(s) == 1 and s[0].endswith('skins/t/Ahri_3.webp'), f'{tag} pilier de la cordée en skin {s}')
        s = srcs(pg, '.rf .rteam .med img')
        chk(len(s) == 6 and all('skins/t/' in x for x in s), f'{tag} cordée du Panthéon en skin {s}')
        s = srcs(pg, '.rf .log li .med img'); want = [exp(l['c'], skr(A, l['c'], l)) for l in A['log']]
        chk(len(s) == len(want) and all(a.endswith(w) for a, w in zip(s, want)), f'{tag} carnet du Panthéon : skin de chaque ligne')
        s = srcs(pg, '#pvIn .nd img')
        chk(len(s) == 15 and srcs(pg, '#pvIn .nd[data-g="4"] img')[0].endswith('skins/t/Ahri_4.webp') and srcs(pg, '#pvIn .nd[data-g="5"] img')[0].endswith('img/Lux.webp'), f'{tag} aperçu de la montagne en skin')
        if W == 390: pg.wait_for_timeout(400); pg.screenshot(path=srv.SHOTS + '/sp_pantheon.png')
        pg.click('#pvw'); pg.wait_for_timeout(500)
        for h in (1, 4, 7, 12):
            l = next(x for x in A['log'] if x['h'] == h and x['r'] in 'VD')
            chk(srcs(pg, f'#souvIn .nd[data-g="{h}"] img')[0].endswith(exp(l['c'], skr(A, l['c'], l))), f'{tag} souvenir game {h} en skin')
        chk(all(x.startswith('img/') for x in srcs(pg, '#souvIn .cpx img')), f'{tag} souvenir : captures en Classique')
        if W == 390: pg.screenshot(path=srv.SHOTS + '/sp_souvenir.png')
        pg.click('#souvRe'); seen = set()
        for _ in range(40):
            pg.wait_for_timeout(120)
            t = pg.inner_text('#rpCap') if pg.locator('#rpCap').is_visible() else ''
            import re as _re
            m = _re.search(r'Game (\d+)', t); s = srcs(pg, '#rpCap .med img')
            if m and s:
                h = int(m.group(1)); l = next(x for x in A['log'] if x['h'] == h and x['r'] in 'VD')
                if h not in seen:
                    seen.add(h); chk(s[0].endswith(exp(l['c'], skr(A, l['c'], l))), f'{tag} bulle de Rejouer game {h} en skin {s}')
                if h == 5 and W == 390: pg.screenshot(path=srv.SHOTS + '/sp_rejouer.png')
            if len(seen) >= 6: break
        chk(len(seen) >= 6, f'{tag} Rejouer : bulles vues {sorted(seen)}')
        chk(len(errs) == 0, f'{tag} erreurs JS {errs[:2]}')
        ctx.close()
    b.close()
print(f'{ok} OK, {fail} échec(s)')
raise SystemExit(1 if fail else 0)
