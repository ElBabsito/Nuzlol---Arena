# Petits messages « carte posée » et sacoche (27/12) : vraie animation des gains et des pertes, compteur, clic pour passer, dette, page rechargée ; 3 tailles PC et téléphone en paysage
import json,srv
from playwright.sync_api import sync_playwright
srv.serve();ok=fail=0
def chk(c,m):
    global ok,fail
    if c: ok+=1
    else: fail+=1;print('ÉCHEC :',m)
T=['Garen','Jinx','Leona']
def mk(**k):
    r={'n':1,'start':'x','team':T,'dead':[],'active':'Garen','wins':4,'losses':0,'caps':1,'camps':[],'log':[{'c':'Garen','r':'V','t':'x','h':i} for i in (4,3,2,1)],'build':{c:'AP' for c in T},'rerolls':2,'top1':0,'bon':{'bouclier':1},'pb':{},'skin':{},'fz':{},'ot':{},'idle':{},'ev':{'g':5,'k':'defi','st':1,'d':{'id':'build'}}}
    r.update(k);return r
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for W,H,ph in ((1366,768,0),(1600,900,0),(1920,1080,0),(873,393,1)):
        t=f'{W}x{H}';c=b.new_context(service_workers='block',viewport={'width':W,'height':H},**(dict(device_scale_factor=2,is_mobile=True,has_touch=True) if ph else {}));srv.routes(c,ev=True,ph=bool(ph));c.add_init_script('window.__nzFlyFast=0')
        pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html')
        fr=lambda:next(f for f in pg.frames if f.query_selector('#sac'))
        def put(r):
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_selector('#sac') if not ph else pg.wait_for_timeout(1800)
        def play(r,b_):
            put(r);F=fr();F.click('#cur');F.wait_for_selector('.arn')
            if not F.query_selector('.tst'): # t_sacoche passe par le vrai escalier
                F.click('#gE');F.wait_for_selector('.arn.p2',timeout=20000);F.wait_for_timeout(700)
            if F.query_selector('.tst'): F.click(b_)
            else: F.click('.st[data-p="%d"]'%{'#gT':1,'#gL':5}[b_]);F.wait_for_timeout(500);F.click('#gV')
            F.wait_for_timeout(100)
            if b_=='#gL' and F.query_selector('.tst .defeat'): F.click('.tst .defeat')
            F.wait_for_selector('.plq .row2 button,#adOk',timeout=40000)
            if F.query_selector('#adOk'): F.click('#adOk');F.wait_for_selector('.plq .row2 button',timeout=20000)
            F.wait_for_timeout(500);return F
        S=lambda F:json.loads(F.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run'];n=lambda F:F.inner_text('#sac b') if F.is_visible('#sac b') else ''
        F=play(mk(),'#gT');q=F.evaluate("()=>{const r=document.querySelector('.plq').getBoundingClientRect(),c=document.querySelector('.pcd').getBoundingClientRect();return [c.left,Math.min(c.top,r.top),r.right,Math.max(c.bottom,r.bottom),innerWidth,innerHeight]}")
        chk(q[0]>=0 and q[1]>=0 and q[2]<=q[4] and q[3]<=q[5],f'{t} carte et plaque dans l’écran {q}');x=F.inner_text('.plq');chk('1ère' in x and x.upper().count('+1')==2 and '+3' in x and F.locator('.plq .g').count()==3,f'{t} deux gains et l’or dans la même fenêtre {x!r}')
        s=S(F);chk(s['rerolls']==3 and s['bon']['bouclier']==2,f'{t} gains enregistrés avant l’animation');chk(n(F)=='3',f'{t} sacoche : ancien compte ({n(F)})')
        F.click('#bOk');F.wait_for_timeout(300);chk(F.locator('.flyo').count()==5,f'{t} deux objets et trois pièces volent');F.wait_for_selector('.flyc',state='detached',timeout=30000);chk(n(F)=='5' and F.locator('.flyo').count()==0 and F.evaluate("!document.getElementById('sac').classList.contains('op')"),f'{t} compteur à 5, sacoche refermée')
        F=play(mk(),'#gT');F.click('#bOk');F.wait_for_timeout(350);F.evaluate("document.getElementById('ov').click()");F.wait_for_timeout(120);chk(F.locator('.flyc,.flyo').count()==0 and n(F)=='5',f'{t} clic = animation passée')
        F=play(mk(),'#gT');pg.reload();pg.wait_for_timeout(1800);F=fr();chk(n(F)=='5',f'{t} page rechargée : bon compte')
        for bb,a,z in ((2,'4','3'),(0,'2','2')):
            r=mk(bon={'bouclier':bb} if bb else {});r['ev']['d']={'id':'build'}
            F=play(r,'#gL');x=F.inner_text('.plq').upper();chk('−1' in x and F.locator('.plq.sad').count()==1,f'{t} perte annoncée');v=(S(F).get('bon') or {}).get('bouclier',0);chk(('REMBOURSERA' in x)==(v<0),f'{t} dette annoncée seulement si besoin {v}')
            F.click('#erOk');F.wait_for_selector('.flyc',state='detached',timeout=40000);chk('neg' in F.get_attribute('#sac','class') if v<0 else 'neg' not in F.get_attribute('#sac','class'),f'{t} sacoche rouge seulement en dette');chk(n(F)==str(2+max(0,v)),f'{t} compte après la perte {n(F)} {v}')
        put(mk());F=fr();F.click('#sac');F.wait_for_selector('.zk');F.wait_for_timeout(700);chk(F.locator('.zkF.q .zkI').count()==2,f'{t} intérieur');F.click('.zkI[data-k=bouclier]');F.wait_for_timeout(300);chk('cimetière' in F.inner_text('.zkD'),f'{t} explication');F.click('#zkQ');F.wait_for_timeout(400);chk(F.is_hidden('#ov'),f'{t} croix')
        put(mk(rerolls=0,bon={}));F=fr();chk(n(F)=='',f'{t} vide : pas de chiffre');F.click('#sac');F.wait_for_selector('.zk');chk('vide' in F.inner_text('.zk'),f'{t} sac vide');chk(not er,f'{t} erreurs {er[:2]}');c.close()
    b.close()
print(f't_sacoche : {ok} OK, {fail} échec(s)');raise SystemExit(fail>0)
