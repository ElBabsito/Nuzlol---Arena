# Montagne B : paysage (étages, neige dès la game 40), sentier en terre, cairns, lanternes, marches, lune
import os, time
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve()
URL = 'http://127.0.0.1:8765/index.html'
T5 = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, caps=True):
    log = []
    for i in range(1, g + 1):
        log.append({'c': T5[i % 5], 'r': 'V' if i % 4 else 'D', 't': 'x', 'h': i, **({'top': True} if i % 7 == 0 else {})})
        if caps and i % 3 == 0: log.append({'c': T5[(i + 1) % 5], 'r': 'C', 't': 'x', 'h': i})
    return {'start': 'x', 'team': list(T5), 'dead': [], 'active': 'Ahri', 'wins': g, 'losses': 0, 'caps': g // 3,
            'camps': [x for x in (10, 20, 30, 40) if x <= g], 'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': {}}
def put(pg, r):
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
# distance (px écran) entre un point et le tracé du sentier
DIST = """([x,y])=>{const p=document.querySelector('svg.scn path.trail');const m=p.getScreenCTM();let best=1e9;const n=p.getTotalLength();
 for(let l=0;l<n;l+=2){const q=p.getPointAtLength(l);const sx=m.a*q.x+m.c*q.y+m.e,sy=m.b*q.x+m.d*q.y+m.f;const d=Math.hypot(sx-x,sy-y);if(d<best)best=d}return best}"""
INFO = """()=>{const box=document.getElementById('mtnIn'),s=box.querySelector('svg.scn'),vb=s.viewBox.baseVal;
 const ctr=e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};
 const trees=[...s.querySelectorAll('g[transform]:not(.cairn)')].map(g=>{const r=g.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height]});
 const rocks=[...s.querySelectorAll('polygon[fill="#3A4E76"]')].map(ctr);
 const tents=[...box.querySelectorAll('.ctent svg')].map(ctr);
 return {w:box.clientWidth,vbw:vb.width,vbh:vb.height,h:box.clientHeight,trees,rocks,tents,
  cairns:[...s.querySelectorAll('g.cairn')].map(ctr),flags:[...box.querySelectorAll('.cpx')].map(ctr),cpx:[...box.querySelectorAll('.cpx')].map(e=>{const n=box.querySelector('.nd[data-g="'+e.dataset.g+'"]');if(!n)return null;const a=e.getBoundingClientRect(),b=n.getBoundingClientRect();return [a.left+a.width/2-(b.left+b.width/2),a.top+a.height/2-(b.top+b.height/2),!!e.querySelector('img')]}),cpf:[...box.querySelectorAll('.cpf')].length,evs:[...box.querySelectorAll('.slot.ev')].length+(box.querySelector('.next')&&(+box.querySelector('.next').textContent.replace(/[^0-9]/g,''))%3===0?1:0),flagTxt:box.textContent.includes('Capture'),
  lamps:s.querySelectorAll('circle.lamp').length,steps:s.querySelectorAll('path.step').length,moon:!!s.querySelector('circle[fill="#EDE3C8"]'),
  svgs:box.querySelectorAll(':scope>svg.scn').length,cur:document.getElementById('cur')?ctr(document.getElementById('cur')):null,
  nds:[...box.querySelectorAll('.nd')].map(ctr)}}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H in ((390, 844), (360, 640)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(4000)
        pg.goto(URL); pg.wait_for_timeout(500)
        # ---------- accueil (pas de run) ----------
        i = pg.evaluate(INFO)
        chk(i['svgs'] == 1, f'{W} accueil : un seul paysage')
        chk(abs(i['vbw'] - i['w']) < 1 and abs(i['vbh'] - i['h']) < 1, f'{W} accueil : paysage à la taille de l\'écran {i["vbw"]}x{i["vbh"]} / {i["w"]}x{i["h"]}')
        chk(len(i['cairns']) == 0, f'{W} accueil : pas de cairn')
        chk(i['lamps'] == 4 and i['moon'] and i['steps'] >= 3, f'{W} accueil : 4 lanternes, lune, marches ({i["lamps"]}, {i["moon"]}, {i["steps"]})')
        chk(len(i['trees']) > 60, f'{W} forêt présente ({len(i["trees"])} sapins)')
        for g in (1, 9, 18, 24, 33, 39, 40, 41, 47, 49):
            r = mk(g); put(pg, r); i = pg.evaluate(INFO)
            ncap = sum(1 for l in r['log'] if l['r'] == 'C')
            chk(i['svgs'] == 1, f'{W} g{g} : un seul paysage')
            chk(len(i['cairns']) == ncap, f'{W} g{g} : {len(i["cairns"])} cairns pour {ncap} captures')
            # capture : pastille du champion en haut à droite de son médaillon ; prochaines captures en pointillés
            chk(len(i['cpx']) == ncap and all(abs(dx - 17) < 2.5 and abs(dy + 14) < 2.5 and im for dx, dy, im in [c for c in i['cpx'] if c]), f'{W} g{g} : pastilles de capture {i["cpx"][:3]}')
            chk(i['cpf'] == i['evs'] and i['cpf'] == len([k for k in range(g + 1, 50) if k % 3 == 0]), f'{W} g{g} : {i["cpf"]} ronds en pointillés pour {i["evs"]} games de capture à venir')
            chk(not i['flagTxt'], f'{W} g{g} : plus d\'étiquette « Capture » sur le chemin')
            # chaque cairn à côté de sa pastille
            for c in i['cairns']:
                d = min((abs(c[1] - f[1]) for f in i['flags']), default=999)
                chk(d < 70, f'{W} g{g} : cairn près d\'un drapeau ({d:.0f})')
            # rond « Game N » et médaillons sur le sentier
            if i['cur']: chk(pg.evaluate(DIST, i['cur']) < 3, f'{W} g{g} : Game {g+1} sur le sentier')
            ds = [pg.evaluate(DIST, n) for n in i['nds'][-6:]]
            chk(all(d < 3 for d in ds), f'{W} g{g} : médaillons sur le sentier {[round(d,1) for d in ds]}')
            # rien de décor sur les tentes
            for t in i['tents']:
                chk(all(((x - t[0]) ** 2 + (y - t[1]) ** 2) ** .5 > 26 for x, y in i['trees'] + i['rocks']), f'{W} g{g} : tente dégagée {t}')
            # le rond courant reste cliquable (rien par-dessus)
            if i['cur']:
                top = pg.evaluate("([x,y])=>{const e=document.elementFromPoint(x,y);return e?(e.id||String(e.getAttribute('class'))):null}", i['cur'])
                chk(top in ('cur',) or 'next' in str(top), f'{W} g{g} : rond Game cliquable ({top})')
        # trace dorée : parcourue jusqu'au rond courant
        put(pg, mk(18))
        dn = pg.evaluate("()=>{const ps=[...document.querySelectorAll('svg.scn path[stroke=\"#E6CB86\"]')];return ps.length?ps[0].getBBox().y:null}")
        cy = pg.evaluate("()=>{const H=(50+1)*66+260,base=H-70;return base-18*66}")
        chk(dn is not None and abs(dn - cy) < 4, f'{W} trace dorée jusqu\'au dernier médaillon, game 18 ({dn} / {cy})')
        td = pg.evaluate("()=>{const p=document.querySelector('svg.scn path[stroke-dasharray=\"3 7\"]');return p.getBBox().y+p.getBBox().height}")
        chk(abs(td - cy) < 4, f'{W} pointillés à partir de la game 18 ({td:.0f} / {cy})')
        # neige : sentier enneigé à partir de la game 40 seulement
        sn = pg.evaluate("()=>{const p=document.querySelector('svg.scn path[stroke=\"#B9C4D6\"]');return p.getBBox().y+p.getBBox().height}")
        py40 = pg.evaluate("()=>{const H=(50+1)*66+260,base=H-70;return base-40*66}")
        chk(sn <= py40 + 2, f'{W} sentier enneigé au-dessus de la game 40 ({sn:.0f} / {py40})')
        # même dessin d'un rendu à l'autre (cache) et rendu rapide
        a1 = pg.evaluate("()=>document.querySelector('svg.scn').innerHTML.length")
        t = pg.evaluate("()=>{const t=performance.now();for(let k=0;k<20;k++)render(false);return (performance.now()-t)/20}")
        a2 = pg.evaluate("()=>document.querySelector('svg.scn').innerHTML.length")
        chk(a1 == a2, f'{W} dessin identique d\'un rendu à l\'autre')
        chk(t < 60, f'{W} rendu rapide ({t:.1f} ms)')
        # changement de taille d'écran : le paysage suit
        pg.set_viewport_size({'width': W - 40, 'height': H}); pg.wait_for_timeout(400)
        i = pg.evaluate(INFO)
        chk(abs(i['vbw'] - i['w']) < 1 and i['w'] == W - 40, f'{W} après redimensionnement : {i["vbw"]} / {i["w"]}')
        chk(pg.evaluate(DIST, i['cur']) < 3, f'{W} redimensionné : Game sur le sentier')
        pg.set_viewport_size({'width': W, 'height': H}); pg.wait_for_timeout(300)
        # run sans capture (ancienne sauvegarde minimale)
        put(pg, mk(12, caps=False)); i = pg.evaluate(INFO)
        chk(len(i['cairns']) == 0, f'{W} sans capture : aucun cairn')
        # vraie partie cliquée : une capture ajoute un cairn
        pg.evaluate("localStorage.removeItem('nuzlocke-arena-v2')"); pg.reload(); pg.wait_for_timeout(500)
        pg.click('text=Lancer une partie'); pg.wait_for_timeout(500)
        pg.locator('.cw').nth(0).click(); pg.wait_for_timeout(200); pg.locator('.selbar button').last.click(); pg.wait_for_timeout(500)
        pg.locator('.cw').nth(0).click(); pg.wait_for_timeout(200); pg.locator('.selbar button').last.click(); pg.wait_for_timeout(500); pg.click('#duoGo'); pg.wait_for_timeout(600)
        for k in range(3):
            pg.click('#cur'); pg.wait_for_timeout(300); pg.click('#gW'); pg.wait_for_timeout(700)
            for _ in range(6):
                if pg.is_hidden('#ov'): break
                if pg.locator('#cpOk').count(): pg.locator('.cw').nth(0).click(); pg.wait_for_timeout(200); pg.click('#cpOk')
                elif pg.locator('button:has-text("Super")').count(): pg.click('button:has-text("Super")')
                pg.wait_for_timeout(500)
        i = pg.evaluate(INFO)
        chk(len(i['cairns']) == 1, f'{W} partie cliquée : 1 cairn après la capture de la game 3 ({len(i["cairns"])})')
        chk(pg.evaluate(DIST, i['cur']) < 3, f'{W} partie cliquée : Game 4 sur le sentier')
        pg.screenshot(path=os.path.join(srv.SHOTS, f'montagne_{W}.png'))
        chk(not errs, f'{W} erreurs JS : {errs}')
        ctx.close()
    # ---------- sommet : plus d'étiquette « Sommet · 50 », drapeau agrandi planté sur la pointe, hors du titre et des boutons ----------
    OVL = """()=>{const R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
     const box=document.getElementById('mtnIn'),s=box.querySelector('svg.scn'),sr=s.getBoundingClientRect();
     const sn=[...s.querySelectorAll('path')].find(e=>e.getAttribute('fill')=='url(#mSnow)'),m=sn.getAttribute('d').match(/^M([\\d.]+),([\\d.]+)/);
     const fl=box.querySelectorAll('svg.pkf'),f=fl[0],fr=f.getBoundingClientRect(),fab=document.getElementById('fab'),h=box.querySelector('.pkh');
     return {peak:document.querySelectorAll('.peak').length,txt:box.textContent.includes('Sommet'),nfl:fl.length,fl:R(f),fw:fr.width,fh:fr.height,
      pole:fr.left+fr.width*2/28,poleB:fr.bottom,apex:[sr.left+ +m[1],sr.top+ +m[2]],halo:h?R(h):null,
      brand:R(document.querySelector('.brand')),fab:fab.hidden?null:R(fab),vw:innerWidth}}"""
    inter = lambda a, c: not (a[2] <= c[0] or c[2] <= a[0] or a[3] <= c[1] or c[3] <= a[1])
    for W, H in ((320, 568), (360, 640), (390, 844), (412, 915)):
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=True); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(4000)
        pg.goto(URL); pg.wait_for_timeout(500)
        for g in (None, 12, 40, 49, 50):
            if g is not None: put(pg, mk(g))
            pg.evaluate("document.getElementById('mtn').scrollTop=0"); pg.wait_for_timeout(150)
            o = pg.evaluate(OVL); tag = f'{W} {"accueil" if g is None else "g"+str(g)}'
            chk(o['peak'] == 0 and not o['txt'], f'{tag} : plus d\'étiquette « Sommet · 50 »')
            chk(o['nfl'] == 1, f'{tag} : un seul drapeau ({o["nfl"]})')
            chk(abs(o['fw'] - 34) < 0.6 and abs(o['fh'] - 41) < 0.6, f'{tag} : drapeau agrandi 34×41 ({o["fw"]:.1f}×{o["fh"]:.1f})')
            chk(abs(o['pole'] - o['apex'][0]) < 0.8, f'{tag} : mât sur la pointe ({o["pole"]:.1f} / {o["apex"][0]:.1f})')
            chk(3 <= o['poleB'] - o['apex'][1] <= 8, f'{tag} : mât planté dans la neige ({o["poleB"] - o["apex"][1]:.1f} px)')
            chk(o['halo'] is not None and o['halo'][0] < o['pole'] < o['halo'][2] and o['halo'][1] < o['fl'][1] + 12 < o['halo'][3], f'{tag} : halo derrière le drapeau')
            chk(not inter(o['fl'], o['brand']), f'{tag} : drapeau hors du titre {o["fl"]} / {o["brand"]}')
            if o['fab']: chk(not inter(o['fl'], o['fab']), f'{tag} : drapeau hors des boutons {o["fl"]} / {o["fab"]}')
            chk(o['fl'][0] >= 0 and o['fl'][2] <= o['vw'], f'{tag} : drapeau entier dans l\'écran')
            if W == 360 and g == 49: pg.screenshot(path=os.path.join(srv.SHOTS, 'sommet_360.png'))
        # redimensionnement : le drapeau suit la pointe
        pg.set_viewport_size({'width': W + 37, 'height': H}); pg.wait_for_timeout(400); pg.evaluate("document.getElementById('mtn').scrollTop=0")
        o = pg.evaluate(OVL); chk(abs(o['pole'] - o['apex'][0]) < 0.8 and 3 <= o['poleB'] - o['apex'][1] <= 8, f'{W}→{W+37} redimensionné : mât sur la pointe ({o["pole"]:.1f} / {o["apex"]})')
        chk(not errs, f'{W} sommet : erreurs JS : {errs}')
        ctx.close()
    b.close()
print(f'montagne : {ok} OK, {fail} échec(s)')
