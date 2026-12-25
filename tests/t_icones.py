# Icônes de build (images peintes du 23/12) : fichiers, bonne image pour chaque build sur tous les écrans, ni rond ni cadre, rien ne dépasse, verrou, hors connexion
import json, os, re
from PIL import Image
from playwright.sync_api import sync_playwright
import srv
ok = fail = 0
def chk(c, m):
    global ok, fail
    if c: ok += 1
    else: fail += 1; print('ÉCHEC :', m)
srv.serve(); URL = 'http://127.0.0.1:8765/index.html'
F = {'AP': 'ap', 'Tank': 'tank', 'Bruiser': 'bruiser', 'Létalité': 'letalite', 'Tireur': 'tireur', 'On-hit': 'onhit', 'AD': 'ad', 'Support': 'support', 'Enclume': 'enclume'}
SW = open(os.path.join(srv.ROOT, 'sw.js'), encoding='utf-8').read()
for b, f in F.items():
    im = Image.open(os.path.join(srv.ROOT, 'img/build', f + '.webp')); a = im.convert('RGBA').getchannel('A'); bb = a.point(lambda v: 255 if v > 40 else 0).getbbox()
    chk(im.size == (256, 256) and a.getpixel((0, 0)) == 0 and a.getpixel((255, 255)) == 0 and a.getextrema()[1] == 255, f'{b} : 256 px, fond transparent')
    chk(max(bb[2] - bb[0], bb[3] - bb[1]) >= 240, f'{b} : remplit son carré {bb}')
    chk(f"'{f}'" in SW, f'{b} : dans le cache hors connexion')
def run(b, w=5, team=('Ahri', 'Jinx')):
    return {'f2': 1, 'n': 1, 'start': 'x', 'team': list(team), 'dead': [], 'wins': w, 'losses': 0, 'caps': 0, 'camps': [], 'reserve': [], 'rerolls': 0, 'top1': 0, 'bon': {'stratege': 1}, 'build': {c: b for c in team}, 'log': [{'c': 'Ahri', 'r': 'V', 't': 'x', 'h': i + 1} for i in range(w)][::-1]}
IM = """async s=>{const r=[];for(const e of document.querySelectorAll(s+' svg.bimg')){const h=e.querySelector('image').getAttribute('href'),i=new Image();i.src=h;await i.decode().catch(()=>{});const a=e.getBoundingClientRect(),p=e.closest('button').getBoundingClientRect(),c=getComputedStyle(e),q=getComputedStyle(e.parentElement);
 r.push({h,n:i.naturalWidth,w:a.width,hh:a.height,in:a.left>=p.left&&a.right<=p.right&&a.top>=p.top-1&&a.bottom<=p.bottom+1,bg:c.backgroundColor,rad:c.borderRadius,bd:e.parentElement.tagName=='I'?q.borderTopWidth:'0px',f:c.filter,ov:[...e.closest('button').querySelectorAll('b,span,em')].some(t=>{const z=t.getBoundingClientRect();return z.width&&z.left<a.right-1&&z.right>a.left+1&&z.top<a.bottom-1&&z.bottom>a.top+1})})}return r}"""
def good(r, builds, mn, tag):
    chk([x['h'] for x in r] == [f'img/build/{F[b]}.webp' for b in builds], f"{tag} bonnes images {[x['h'] for x in r]}")
    chk(all(x['n'] == 256 for x in r), f'{tag} images chargées')
    chk(all(x['w'] >= mn and abs(x['w'] - x['hh']) < 1 for x in r), f"{tag} taille {[(x['w'], x['hh']) for x in r]}")
    chk(all(x['in'] and not x['ov'] for x in r), f'{tag} rien ne dépasse ni ne recouvre le texte {r}')
    chk(all(x['bg'] == 'rgba(0, 0, 0, 0)' and x['rad'] in ('0px', '') and x['bd'] == '0px' for x in r), f'{tag} ni rond ni cadre {r[:1]}')
BN = list(F)
with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(1024, 600), (1280, 720), (1440, 900), (1920, 1080), (2560, 1440), (320, 568), (360, 740), (393, 851)]:
        ctx = br.new_context(viewport={'width': W, 'height': H}, service_workers='block'); srv.routes(ctx); ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false}')")
        pg = ctx.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL); T = f'{W}x{H}'; pc = W >= 1024
        def put(r): pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))", r); pg.reload(); pg.wait_for_timeout(300)
        for b in BN:
            put(run(b)); pg.evaluate("openFiche('Ahri')"); pg.wait_for_timeout(120)
            r = pg.evaluate(IM, '.pnb' if pc else '.frow'); good(r, [b], 22 if pc else 34, f'{T} bouton {b}'); chk(r and r[0]['f'] == 'none', f'{T} {b} : pleine couleur')
        pg.evaluate("openBuilds('Ahri')"); pg.wait_for_timeout(250); good(pg.evaluate(IM, '.pnl' if pc else '.blist'), BN, 25 if pc else 34, f'{T} liste')
        if pc: q = pg.locator('.pnl').bounding_box(); chk(q['y'] + q['height'] <= H and q['x'] + q['width'] <= W, f'{T} liste entière à l’écran {q}')
        put(run('Support', 1)); pg.evaluate("openFiche('Ahri')"); pg.wait_for_timeout(120); r = pg.evaluate(IM, '.pnb' if pc else '.frow'); good(r, ['Support'], 22 if pc else 34, f'{T} verrouillé'); chk('saturate' in r[0]['f'], f'{T} verrouillé : icône ternie')
        put(run('AP')); pg.evaluate("openStratege();document.getElementById('ov').hidden=false"); pg.wait_for_timeout(120); chk(pg.locator('.asW').count() == 9, f'{T} Stratège : armurerie (voir t_armurerie)') if pc else good(pg.evaluate(IM, '.blist'), BN, 34, f'{T} Stratège')
        put(run('AP')); pg.evaluate("shinyBuild('Ahri',()=>{});document.getElementById('ov').hidden=false"); pg.wait_for_timeout(120); good(pg.evaluate(IM, '.blist'), ['AP', 'Enclume'], 34, f'{T} shiny')
        chk(not er, f'{T} erreurs {er[:2]}'); ctx.close()
    # hors connexion : les 9 images sont déjà dans le cache, sans jamais avoir été affichées
    ctx = br.new_context(viewport={'width': 1440, 'height': 900}); pg = ctx.new_page(); pg.goto(URL); pg.evaluate("navigator.serviceWorker.ready"); pg.wait_for_timeout(2500); ctx.set_offline(True)
    n = pg.evaluate("async l=>{let n=0;for(const f of l){const r=await caches.match('img/build/'+f+'.webp');if(r&&r.ok)n++}return n}", list(F.values())); chk(n == 9, f'hors connexion : {n}/9'); br.close()
print(f'{ok} OK, {fail} échec(s)'); raise SystemExit(fail > 0)
