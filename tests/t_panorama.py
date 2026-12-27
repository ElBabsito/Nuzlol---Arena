# Écran Équipe « Panorama » (PC, 22/12) : tous les états, builds et paliers, bulles, noms, tailles d'écran, clavier, passage PC <-> téléphone, équipe vide, images manquantes
import json, os
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'
NAMES = {i: n for i, n in json.loads(open(os.path.join(srv.ROOT, 'index.html'), encoding='utf-8').read().split('const LIST=')[1].split(';')[0])}
T5 = ['Warwick', 'Ahri', 'Mordekaiser', 'AurelionSol', 'Yasuo']
def mk(team, w=None, **k):
    w = w or {}; seq = [c for c in w for _ in range(w[c])]; n = len(seq)
    log = [{'c': c, 'r': 'V', 't': 'x', 'h': i + 1, **({'top': 1} if i % 4 == 0 else {})} for i, c in enumerate(seq)][::-1]
    r = {'f2': 1, 'n': 1, 'start': 'x', 'team': team, 'dead': [], 'wins': n, 'losses': 0, 'caps': n // 3, 'camps': [g for g in (10, 20, 30, 40) if g <= n], 'reserve': [], 'rerolls': 0, 'top1': 0, 'log': log, 'build': {c: 'AP' for c in team}}
    r.update(k); return r
FULL = lambda: mk(T5, {'Warwick': 7, 'AurelionSol': 1, 'Ahri': 3, 'Yasuo': 4}, skin={'Warwick': 45, 'Ahri': 28}, nick={'Ahri': 'Renarde'}, shiny={'Ahri': 1}, fz={'Yasuo': 2, 'Mordekaiser': 2}, ot={'Mordekaiser': ['Ahri']}, ko={'Mordekaiser': 1}, idle={'AurelionSol': 8}, bchg={'Yasuo': 1})
st = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
cls = lambda pg: pg.evaluate("document.getElementById('ovBody').classList[0]")
hid = lambda pg: pg.evaluate("document.getElementById('ov').hidden")
def put(pg, r):
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(450)
def pick(pg, c): pg.click(f'.pnw[data-c={c}]'); pg.wait_for_timeout(60)
GEO = """()=>{const R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};const q=s=>[...document.querySelectorAll(s)];
 const W=innerWidth,H=innerHeight,out=q('.pnw,.pnk,.pnn .pntx,.pnv,.pnb,.pnx,.pne,.pnev').filter(e=>{const r=R(e);return r[0]<-1||r[1]<-1||r[2]>W+1||r[3]>H+1}).map(e=>e.className+' '+R(e).map(Math.round));
 const hit=(a,b)=>{a=R(a);b=R(b);return a[0]<b[2]-1&&b[0]<a[2]-1&&a[1]<b[3]-1&&b[1]<a[3]-1};const z=q('.pnn .pntx,.pnv,.pnb,.pnx,.pnk,.pnev'),ov=[];z.forEach((a,i)=>z.slice(i+1).forEach(b=>hit(a,b)&&ov.push(a.className+'/'+b.className)));q('.pnw').forEach((a,i,l)=>l[i+1]&&hit(a,l[i+1])&&ov.push('cartes'));
 q('.pnk').forEach(a=>q('.pnw').forEach(b=>hit(a,b)&&ov.push('rang/carte')));
 const nm=q('.pnw').filter(w=>{const t=R(w.querySelector('.pntx')),c=R(w);return t[0]<c[0]||t[2]>c[2]}).length;
 const f=document.querySelector('.pnf').getBoundingClientRect();return {out,ov,nm,sw:document.documentElement.scrollWidth>W,top:f.top<=0,wide:f.width>=W-1}}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    def new(W, H, **k):
        ctx = b.new_context(viewport={'width': W, 'height': H}, service_workers='block', **k); srv.routes(ctx)
        ctx.add_init_script("if(!localStorage.getItem('nuzlocke-arena-opts'))localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); return ctx, pg, er
    # ---- 1. tailles d'écran : rien ne sort, rien ne se chevauche, 1 à 5 champions
    for W, H in [(1024, 600), (1024, 768), (1280, 720), (1280, 1024), (1366, 768), (1440, 900), (1920, 930), (1920, 1080), (2560, 1080), (2560, 1440), (3440, 1440)]:
        ctx, pg, er = new(W, H); put(pg, FULL()); pg.keyboard.press('Tab'); pg.wait_for_timeout(350); chk(cls(pg) == 'pscr', f'{W}x{H} Tab ouvre le Panorama')
        for c in T5:
            pick(pg, c); pg.wait_for_timeout(330); g = pg.evaluate(GEO); chk(not g['out'] and not g['ov'] and not g['nm'] and not g['sw'] and g['top'] and g['wide'], f'{W}x{H} {c} {g}')
        for i in range(5):
            pg.locator('.pnk').nth(i).click(); q = pg.locator('.pnp').bounding_box(); chk(q['x'] >= 0 and q['y'] >= 0 and q['x'] + q['width'] <= W and q['y'] + q['height'] <= H, f'{W}x{H} bulle {i} {q}')
        pick(pg, 'Warwick'); pg.click('#pnB'); q = pg.locator('.pnl').bounding_box(); chk(q['x'] >= 0 and q['x'] + q['width'] <= W and q['y'] + q['height'] <= H, f'{W}x{H} liste des builds {q}')
        for n in range(1, 5):
            put(pg, mk(T5[:n], {T5[0]: 1})); pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300); g = pg.evaluate(GEO); chk(pg.locator('.pnw').count() == n and not g['out'] and not g['ov'], f'{W}x{H} {n} champion(s) {g}')
        chk(not er, f'{W}x{H} erreurs {er[:2]}'); ctx.close()
    ctx, pg, er = new(1920, 1080)
    # ---- 2. états
    put(pg, FULL()); pg.click('.fb[data-p=team]'); pg.wait_for_timeout(300)
    C = {c: set(pg.get_attribute(f'.pnw[data-c={c}]', 'class').split()) for c in T5}
    chk('leg' in C['Warwick'] and 'shy' in C['Ahri'] and 'ko' in C['Mordekaiser'] and 'sul' in C['AurelionSol'] and 'hot' in C['Yasuo'], f'états {C}')
    chk(pg.inner_text('.pnw[data-c=Mordekaiser] .kk').startswith('Surmené') and pg.inner_text('.pnw[data-c=AurelionSol] .png.d').lower() == 'délaissé' and pg.locator('.pnw[data-c=Yasuo] > .pnfl .fl2').count() == 1, 'étiquettes')
    chk(pg.inner_text('#fW') == '7' and pg.inner_text('#fT') == '2' and pg.locator('.pnk.y').count() == 5, 'Warwick : 7 victoires, 2 top 1, Légende')
    pick(pg, 'Ahri'); chk(pg.inner_text('#fName') == 'Renarde' and pg.locator('.pno').count() == 1 and pg.locator('.pnk.y').count() == 3, 'Ahri : surnom, reflet du shiny, 3 rangs'); chk('skins/p/Ahri_28.webp' in pg.evaluate("document.querySelector('.pnf').style.backgroundImage"), 'fond = skin porté')
    pick(pg, 'Mordekaiser'); chk('surmené. Il pourra rejouer après une partie avec un autre champion.' in pg.text_content('#fzB') and pg.locator('.pnf.ko').count() == 1 and pg.locator('.pno').count() == 0, 'Mordekaiser épuisé, plus de reflet'); chk(pg.locator('.pnas').count() == 0, '0 victoire : sentier vide')
    pick(pg, 'AurelionSol'); chk('part dans 2 games' in pg.inner_text('.pne'), 'Aurelion délaissé')
    pick(pg, 'Yasuo'); chk('Il ne le sera plus après 2 parties avec 2 autres champions.' in pg.text_content('#fzB') and pg.inner_text('#fFz') == 'Très fatigué' and pg.locator('#fFz .fl2').count() == 1, 'Yasuo : 2 flammes')
    pg.hover('.pnv span >> nth=0'); pg.wait_for_function("getComputedStyle(document.querySelector('.pnv u')).opacity==='1'", timeout=5000); chk(pg.evaluate("getComputedStyle(document.querySelector('.pnv u')).opacity") == '1' and pg.inner_text('.pnv u >> nth=0') == '4 victoires', 'bulle des victoires')
    # ---- 2 bis. flammes sans cadre (24/12) : coin de la carte hors de l'image, rien quand il est reposé, phrase au survol, « Fermer » sonore
    F = "()=>[...document.querySelectorAll('.pnw')].map(e=>{const a=e.querySelector('.pnfl'),b=e.querySelector('.pni').getBoundingClientRect(),r=a&&a.getBoundingClientRect();return [e.dataset.c,!!a,!a||(r.left+r.width/2>b.right-3&&r.top+r.height/2<b.top+b.height*.1&&r.top>0&&r.right<innerWidth)]})"
    f = pg.evaluate(F); chk(all(x[2] for x in f), f'flammes dans le coin {f}'); chk({x[0] for x in f if x[1]} == {c for c in T5 if (st(pg).get('fz') or {}).get(c) or (st(pg).get('ko') or {}).get(c)}, f'flamme seulement si fatigué {f}')
    rep = [x[0] for x in f if not x[1]][0]; pick(pg, rep); chk(pg.inner_text('#fFz').strip() in ('Reposé', 'Reposée') and pg.locator('#fFz .flm').count() == 0, 'reposé : texte seul'); pick(pg, 'Yasuo')
    pg.hover('#fFz'); pg.wait_for_function("getComputedStyle(document.querySelector('#fzB')).opacity==='1'", timeout=5000); chk(pg.evaluate("()=>{const c=getComputedStyle(document.querySelector('#fzB')),n=getComputedStyle(document.querySelector('.pne'));return c.textAlign==='center'&&n.backgroundColor==='rgba(0, 0, 0, 0)'}"), 'phrase centrée, sans cadre')
    chk(pg.evaluate("()=>{const c=document.querySelector('.pcf');if(!c)return false;const s=getComputedStyle(c);return s.borderTopWidth==='0px'&&s.backgroundColor==='rgba(0, 0, 0, 0)'}"), 'accueil : flamme sans rond')
    chk('$(\'fClose\').onclick=closeS' in open(os.path.join(srv.ROOT, 'index.html'), encoding='utf-8').read() and 'closeS=()=>{if(!$(\'jBody\'))SFX.tap();close()}' in open(os.path.join(srv.ROOT, 'index.html'), encoding='utf-8').read(), 'Fermer : son')
    # ---- 3. builds
    pg.click('#pnB'); chk(pg.locator('.pnl').count() == 0 and pg.inner_text('.ftoast') == 'Changement utilisé · à volonté au rang Centurion', 'Yasuo : changement déjà utilisé')
    pick(pg, 'AurelionSol'); pg.click('#pnB'); chk(pg.inner_text('.ftoast') == 'Se débloque au rang Légionnaire' and pg.locator('.pnb.no').count() == 1, 'Aurelion verrouillé')
    pick(pg, 'Ahri'); pg.click('#pnB'); chk(pg.locator('.pnl button').count() == 9 and pg.locator('.pnl small').count() == 0, 'shiny : à volonté'); pg.click('.pnl button[data-b="Tank"]'); chk(st(pg)['build']['Ahri'] == 'Tank' and pg.inner_text('#fBuild') == 'Tank' and not (st(pg).get('bchg') or {}).get('Ahri'), 'build du shiny changé')
    pick(pg, 'Warwick'); pg.click('#pnB'); pg.click('.pnl button[data-b="Létalité"]'); chk(st(pg)['build']['Warwick'] == 'Létalité' and pg.locator('.pnw.on').get_attribute('data-c') == 'Warwick', 'légende : build direct')
    pg.click('#pnB'); pg.click('.pnl button.y'); chk(pg.locator('.pnl').count() == 0 and st(pg)['build']['Warwick'] == 'Létalité', 'build actuel : la liste se referme')
    put(pg, mk(['Ahri', 'Jinx'], {'Ahri': 3})); pg.click('.fb[data-p=team]'); pg.click('#pnB'); chk('1 seul changement' in pg.inner_text('.pnl'), 'mention du changement unique')
    pg.click('.pnl button[data-b="AD"]'); pg.click('button:has-text("Annuler")'); chk(st(pg)['build']['Ahri'] == 'AP' and pg.locator('.pnl').count() == 1, 'annuler : rien ne change, retour à la liste')
    pg.click('.pnl button[data-b="AD"]'); pg.click('button:has-text("Confirmer")'); chk(st(pg)['build']['Ahri'] == 'AD' and st(pg)['bchg'] == {'Ahri': 1} and pg.locator('.pnb.no').count() == 1 and cls(pg) == 'pscr', 'confirmer : changé, verrouillé')
    pg.reload(); pg.wait_for_timeout(400); pg.click('.fb[data-p=team]'); chk(pg.inner_text('#fBuild') == 'AD', 'gardé après rechargement')
    # ---- 4. bonus de rang : victoires comptées différentes des victoires jouées
    r = mk(['Ahri', 'Jinx'], {'Ahri': 4}, pb={'Ahri': 1}); put(pg, r); pg.click('.fb[data-p=team]'); chk(pg.inner_text('#fW') == '4' and pg.locator('.pnk.y').count() == 4 and '5 pour les rangs' in pg.evaluate("document.querySelector('.pnv u').textContent"), 'bonus du mentor compté dans les rangs')
    # ---- 5. fermetures et clavier
    pg.locator('.pnk').nth(4).click(); chk('Cadre légendaire' in pg.inner_text('.pnp') and 'Encore' not in pg.inner_text('.pnp'), 'bulle Dux Bellorum, sans compte de victoires'); pg.locator('.pnk').nth(4).click(); chk(pg.locator('.pnp').count() == 0, '2e clic la referme')
    pg.locator('.pnk').nth(1).click(); pg.mouse.click(960, 640); chk(pg.locator('.pnp').count() == 0 and not hid(pg), 'clic à côté : la bulle se ferme, l’écran reste')
    pg.click('#pnB'); pg.keyboard.press('Escape'); chk(pg.locator('.pnl').count() == 0 and cls(pg) == 'pscr', 'Échap ferme la liste'); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); chk(pg.locator('.vol').count() > 0, 'Échap : Options'); pg.keyboard.press('Tab'); pg.wait_for_timeout(200); chk(cls(pg) == 'pscr' and not hid(pg), 'Tab : Équipe'); pg.keyboard.press('Tab'); chk(hid(pg), 'Tab : montagne')
    pg.click('.fb[data-p=team]'); pg.keyboard.press('Space'); chk(hid(pg), 'Espace : montagne'); pg.click('.fb[data-p=team]'); pg.click('#fClose'); chk(hid(pg), 'croix')
    pick2 = pg.locator('#pcTeam .pcm').nth(1); pick2.click(); chk(pg.locator('.pnw.on').get_attribute('data-c') == 'Jinx', 'médaillon : ouvre sur ce champion')
    # ---- 6. surnoms (16 caractères, balises) et tous les noms de champions
    for v, a in (('W' * 16, 'W' * 16), ('<img src=x onerr', '<img src=x onerr'), ('  ', 'Jinx')):
        pg.click('#fName'); pg.fill('#nkIn', v); pg.press('#nkIn', 'Enter'); pg.wait_for_timeout(120); g = pg.evaluate(GEO); chk(pg.inner_text('#fName') == a and pg.locator('.pscr img:not([src^="img/ic/"])').count() == 0 and not g['ov'] and not g['nm'] and not g['out'], f'surnom {v!r} {pg.inner_text("#fName")!r} {g}')
    ids = list(NAMES)
    for i in range(0, len(ids), 5):
        t = ids[i:i + 5]; put(pg, mk(t)); pg.click('.fb[data-p=team]'); pg.evaluate('document.fonts.ready')
        for c in t:
            pick(pg, c); g = pg.evaluate(GEO); chk(pg.inner_text('#fName') == NAMES[c] and not g['ov'] and not g['nm'] and not g['out'], f'nom {c} {g}')
    # ---- 7. un seul champion : pas de fatigue ; équipe vide
    put(pg, mk(['Annie'], {'Annie': 1}, fz={'Annie': 2})); pg.click('.fb[data-p=team]'); chk(pg.locator('.pne,.png,.pnfl').count() == 0, 'solo : pas de fatigue')
    pg.evaluate("close()"); put(pg, mk([], {'Annie': 1}, archived=1)); q = pg.locator('.fb[data-p=team]'); (q.click() if q.is_visible() and hid(pg) else None); chk(cls(pg) != 'pscr' or hid(pg), 'équipe vide : pas de Panorama')
    # ---- 8. PC <-> téléphone, écran ouvert
    put(pg, FULL()); pg.click('.fb[data-p=team]'); pick(pg, 'Yasuo'); pg.click('#pnB'); pg.set_viewport_size({'width': 1300, 'height': 760}); pg.wait_for_timeout(400); chk(cls(pg) == 'pscr' and pg.locator('.pnw.on').get_attribute('data-c') == 'Yasuo' and not pg.evaluate(GEO)['out'], 'fenêtre redimensionnée : même champion')
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(400); chk(cls(pg) == 'fscr' and 'Yasuo' in pg.inner_text('#fName'), f'devient la fiche du téléphone {cls(pg)}'); pg.set_viewport_size({'width': 1440, 'height': 900}); pg.wait_for_timeout(400); chk(cls(pg) == 'pscr', 'redevient le Panorama')
    chk(not er, f'erreurs {er[:3]}'); ctx.close()
    # ---- 9. images manquantes : repli
    ctx, pg, er = new(1440, 900); ctx.route('**/skins/p/*', lambda r: r.fulfill(status=404, body='')); put(pg, FULL()); pg.click('.fb[data-p=team]'); pg.wait_for_timeout(500); chk('art/Warwick.webp' in pg.evaluate("document.querySelector('.pnf').style.backgroundImage") and not er, 'image manquante : illustration de base'); ctx.close()
    # ---- 10. téléphone inchangé
    ctx, pg, er = new(390, 844, is_mobile=True, has_touch=True); put(pg, FULL()); pg.click('.fb[data-p=team]'); chk(cls(pg) == 'tscr' and pg.locator('.pnw').count() == 0, 'téléphone : pile de cadres'); pg.click('.tlist .cw >> nth=0'); chk(cls(pg) == 'fscr' and pg.locator('.frow[data-k=skin]').count() == 1, 'téléphone : fiche'); chk(not er, f'téléphone {er}'); ctx.close()
    b.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(bool(fail))
