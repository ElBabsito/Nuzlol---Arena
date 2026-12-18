# Montagne illustrée (image Gemini avec sentier peint) : games posées sur le sentier, camps = tentes de l'image,
# V2 (game en cours + 2 suivantes, le reste dans la brume), mer de nuages, lanternes, drapeau, PC et téléphone.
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
T5 = ['Ahri', 'Garen', 'Jinx', 'Lux', 'Thresh']
def mk(g, caps=True):
    log = []
    for i in range(1, g + 1):
        log.append({'c': T5[i % 5], 'r': 'V' if i % 4 else 'D', 't': 'x', 'h': i, **({'top': True} if i % 7 == 0 else {})})
        if caps and i % 3 == 0: log.append({'c': T5[(i + 1) % 5], 'r': 'C', 't': 'x', 'h': i})
    return {'start': 'x', 'team': list(T5), 'dead': [], 'active': 'Ahri', 'wins': g, 'losses': 0, 'caps': g // 3,
            'camps': [x for x in (10, 20, 30, 40) if x <= g], 'reserve': [], 'log': log, 'rerolls': 0, 'top1': 0, 'build': {}}
def put(pg, r):
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(700)
    pg.evaluate("document.querySelectorAll('.ov').forEach(o=>o.hidden=true)")
INFO = """()=>{const box=document.getElementById('mtnIn'),m=document.getElementById('mtn'),bb=box.getBoundingClientRect(),mb=m.getBoundingClientRect();
 const ctr=e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2-bb.x,r.y+r.height/2-bb.y]};
 const im=box.querySelector('img.mimg'),ir=im?im.getBoundingClientRect():null,fog=box.querySelector('.fogL');
 const tr=box.querySelector('svg.scn path.trail'),pts=[];
 if(tr&&tr.getAttribute('d')){const M=tr.getScreenCTM(),n=tr.getTotalLength();for(let l=0;l<=n;l+=2){const q=tr.getPointAtLength(l);pts.push([M.a*q.x+M.c*q.y+M.e-bb.x,M.b*q.x+M.d*q.y+M.f-bb.y])}}
 return {W:box.clientWidth,H:box.clientHeight,boxW:m.clientWidth,img:!!im,imgOk:im?im.complete&&im.naturalWidth>0:false,
  il:ir?ir.x-mb.x:0,ix:ir?ir.x-bb.x:0,iy:ir?ir.y-bb.y:0,ir:ir?ir.right-mb.x:0,ih:ir?ir.height:0,
  nds:[...box.querySelectorAll('.nd')].map(e=>[+e.dataset.g,...ctr(e)]),
  slots:[...box.querySelectorAll('.slot')].map(ctr),slotG:[...box.querySelectorAll('.evm[data-g]')].map(e=>+e.dataset.g),
  cur:document.getElementById('cur')?ctr(document.getElementById('cur')):null,
  cpf:box.querySelectorAll('.cpf').length,cairns:box.querySelectorAll('svg.scn g.cairn').length,ncpx:box.querySelectorAll('.cpx').length,
  fog:fog?fog.getBoundingClientRect().height:null,fogCss:fog?[getComputedStyle(fog).position,getComputedStyle(fog).backgroundImage.startsWith('linear-gradient')]:null,cCss:[...box.querySelectorAll('.fogC,.fogLamp')].every(e=>getComputedStyle(e).position==='absolute'&&getComputedStyle(e).backgroundImage.startsWith('radial-gradient')),fogC:box.querySelectorAll('.fogC').length,lamps:[...box.querySelectorAll('.fogLamp')].map(ctr),
  clab:[...box.querySelectorAll('.clab')].map(e=>[+e.dataset.camp,...ctr(e)]),
  flag:box.querySelector('.pkf')?ctr(box.querySelector('.pkf')):null,
  trail:pts,scrollTop:m.scrollTop,mh:m.clientHeight}}"""
EXP = """(g)=>{const box=document.getElementById('mtnIn'),m=document.getElementById('mtn'),W=box.clientWidth,PC=matchMedia('(min-width:1024px)').matches,BW=m.clientWidth;
 const S=PC?Math.max(2,BW/MIMG.w):Math.max(1.75,W/222),CX=PC?MIMG.w/2:MIMG.cx,sx=x=>W/2+(x-CX)*S;
 return {S,pts:MIMG.G.map(p=>[sx(p[0]),Math.round(p[1]*S)]),tents:MIMG.tents.map(t=>[sx(t[0]),t[1]*S]),lamps:MIMG.lamps.map(t=>[sx(t[0]),t[1]*S]),sum:[sx(MIMG.sum[0]),MIMG.sum[1]*S],x0:sx(0),H:Math.round(MIMG.h*S)}}"""
def d2(a, b): return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
SIZES = [((320, 640), True), ((360, 640), True), ((390, 844), True), ((412, 915), True), ((1280, 720), False), ((1440, 900), False), ((1920, 1080), False)]
with sync_playwright() as p:
    b = p.chromium.launch()
    # le relevé du sentier : 51 points, montants, espacements raisonnables
    ctx = b.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); srv.routes(ctx); pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(400)
    G = pg.evaluate("MIMG.G")
    chk(len(G) == 51, f'51 positions de game ({len(G)})')
    gaps = [d2(G[i], G[i + 1]) for i in range(50)]
    chk(min(gaps) > 16 and max(gaps) < 90, f'espacement entre games sur l\'image {min(gaps):.0f}–{max(gaps):.0f} px')
    chk(all(0 < x < 756 and 0 < y < 1344 for x, y in G), 'toutes les games dans l\'image')
    chk(G[0][1] > G[25][1] > G[50][1], 'on monte du bas vers le sommet')
    T = pg.evaluate("MIMG.tents"); L = pg.evaluate("MIMG.lamps")
    for k in range(4): chk(d2(G[(k + 1) * 10], L[k]) < 36, f'camp {k+1} : game {(k+1)*10} à côté de la lanterne ({d2(G[(k+1)*10], L[k]):.0f} px)')
    chk(d2(G[50], pg.evaluate("MIMG.sum")) < 4, 'game 50 sur la pointe')
    ctx.close()
    for (W, H), mob in SIZES:
        tag = f'{W}x{H}'
        ctx = b.new_context(service_workers='block', viewport={'width': W, 'height': H}, device_scale_factor=1, has_touch=mob); srv.routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.set_default_timeout(5000)
        pg.goto(URL); pg.wait_for_timeout(500)
        for g in (0, 1, 2, 9, 10, 18, 24, 33, 39, 40, 46, 47, 48, 49):
            r = mk(g); put(pg, r); pg.wait_for_function("()=>{const i=document.querySelector('img.mimg');return i&&i.complete}"); i = pg.evaluate(INFO); e = pg.evaluate(EXP, g)
            ncap = sum(1 for l in r['log'] if l['r'] == 'C')
            chk(i['img'] and i['imgOk'], f'{tag} g{g} : image chargée')
            chk(i['il'] <= 0.5 and i['ir'] >= i['boxW'] - 0.5, f'{tag} g{g} : l\'image couvre toute la largeur ({i["il"]:.0f}→{i["ir"]:.0f} / {i["boxW"]})')
            chk(abs(i['H'] - e['H']) <= 1 and abs(i['ih'] - e['H']) <= 1, f'{tag} g{g} : hauteur montagne = hauteur image ({i["H"]}, {i["ih"]:.0f}, {e["H"]})')
            chk(abs(i['ix'] - e['x0']) < 1 and abs(i['iy']) < 1, f'{tag} g{g} : image calée sous le sentier ({i["ix"]:.1f},{i["iy"]:.1f} / {e["x0"]:.1f})')
            chk(e['S'] >= (2 if not mob else 1.75), f'{tag} g{g} : zoom {e["S"]:.2f}')
            # médaillons sur le sentier relevé + sur le trait doré
            bad = [n for n in i['nds'] if d2(n[1:], e['pts'][n[0]]) > 2]
            chk(len(i['nds']) == g and not bad, f'{tag} g{g} : {len(i["nds"])} médaillons à leur place ({bad[:2]})')
            if i['trail']:
                far = [n[0] for n in i['nds'] if min(d2(n[1:], q) for q in i['trail']) > 4]
                chk(not far, f'{tag} g{g} : trait doré sous chaque médaillon ({far[:3]})')
            # médaillons dans l'écran en largeur (téléphone : le sentier reste visible)
            if mob:
                xs = [n[1] for n in i['nds']] + [q[0] for q in e['pts']]
                mg = 18 if W >= 360 else 12
                chk(min(xs) >= mg and max(xs) <= W - mg, f'{tag} g{g} : sentier dans l\'écran ({min(xs):.0f}–{max(xs):.0f})')
            # V2
            vis = min(50, g + 3)
            nslots = max(0, min(49, vis) - (g + 2) + 1)
            chk(len(i['slots']) == nslots, f'{tag} g{g} : {len(i["slots"])} games à venir visibles (attendu {nslots})')
            chk(all(x <= vis for x in i['slotG']), f'{tag} g{g} : aucun symbole au-delà de la game {vis} ({i["slotG"]})')
            ecp = len([k for k in range(g + 1, min(49, vis) + 1) if k % 3 == 0])
            chk(i['cpf'] == ecp, f'{tag} g{g} : {i["cpf"]} ronds de capture (attendu {ecp})')
            chk(i['cur'] is not None and d2(i['cur'], e['pts'][g + 1]) < 2, f'{tag} g{g} : game en cours à sa place')
            chk(i['cairns'] == ncap and i['ncpx'] == ncap, f'{tag} g{g} : {i["cairns"]} cairns / {i["ncpx"]} pastilles pour {ncap} captures')
            # brume
            if vis < 50:
                fb = e['pts'][vis][1] - 30
                chk(i['fog'] is not None and abs(i['fog'] - fb) <= 2, f'{tag} g{g} : brume jusqu\'à la game {vis} ({i["fog"]} / {fb})')
                chk(i['fogCss'] == ['absolute', True] and i['cCss'], f'{tag} g{g} : brume réellement dessinée (styles appliqués) {i["fogCss"]}')
                chk(i['cur'][1] > fb + 20, f'{tag} g{g} : game en cours hors de la brume')
                chk(0 < i['fogC'] <= 30, f'{tag} g{g} : {i["fogC"]} nappes de nuages')
                el = [l for l in e['lamps'] if l[1] < fb]
                chk(len(i['lamps']) == len(el), f'{tag} g{g} : {len(i["lamps"])} lanternes dans la brume (attendu {len(el)})')
            else:
                chk(i['fog'] is None and i['fogC'] == 0, f'{tag} g{g} : plus de brume près du sommet')
            # camps : 4 noms sous les tentes de l'image
            chk(len(i['clab']) == 4 and all(abs(c[1] - e['tents'][c[0] // 10 - 1][0]) < 2 and 0 < c[2] - e['tents'][c[0] // 10 - 1][1] < 45 for c in i['clab']), f'{tag} g{g} : noms des camps sous les tentes')
            chk(i['flag'] is not None and abs(i['flag'][0] - e['sum'][0]) < 16 and e['sum'][1] - 50 < i['flag'][1] < e['sum'][1], f'{tag} g{g} : drapeau sur la pointe {i["flag"]} / {e["sum"]}')
            # la game en cours est à l'écran
            if i['cur']: chk(i['scrollTop'] <= i['cur'][1] <= i['scrollTop'] + i['mh'], f'{tag} g{g} : game en cours visible à l\'ouverture')
        chk(not errs, f'{tag} : erreurs {errs[:2]}')
        ctx.close()
    # passage téléphone ↔ PC : la montagne se recalcule (zoom PC, image qui couvre)
    ctx = b.new_context(service_workers='block', viewport={'width': 390, 'height': 844}); srv.routes(ctx); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); put(pg, mk(18))
    for (W, H) in ((1440, 900), (390, 844), (1920, 1080), (360, 640)):
        pg.set_viewport_size({'width': W, 'height': H}); pg.wait_for_timeout(700); i = pg.evaluate(INFO); e = pg.evaluate(EXP, 18)
        chk(abs(i['H'] - e['H']) <= 1 and i['il'] <= 0.5 and i['ir'] >= i['boxW'] - 0.5, f'redimensionné {W}x{H} : image recalculée et couvrante')
        chk(not [n for n in i['nds'] if d2(n[1:], e['pts'][n[0]]) > 2], f'redimensionné {W}x{H} : médaillons à leur place')
    chk(not errs, f'redimensionnement : erreurs {errs[:2]}')
    # hors ligne : l'image est dans la liste du service worker
    sw = open(os.path.join(os.path.dirname(__file__), '..', 'sw.js')).read()
    chk("img/montagne-v1.webp" in sw, 'image dans le cache hors connexion')
    chk(os.path.getsize(os.path.join(os.path.dirname(__file__), '..', 'img', 'montagne-v1.webp')) < 400_000, 'image légère (< 400 Ko)')
    b.close()
print(f'{ok} vérifs OK, {fail} échecs')
