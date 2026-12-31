# Victoire dans l'arène (30/12) : la carte sort tout droit de l'arène ; 1re place : couronne enfilée sur le coin, puis petit message dans l'arène (NZFONTS, NZSHOTS)
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.argv=[R+'/tools/film/essai.py'];os.environ['NZROOT']=R
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read())
O=OUT+'/victoire-';N=[0,0];E=[]
def ok(n,x):N[0]+=1;N[1]+=bool(x);x or print('ECHEC',n)
def boot(c,r):
    pg=c.new_page();pg.on('pageerror',lambda e:E.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html');r.pop('ev',None)
    pg.evaluate("r=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))}",r);pg.reload();pg.wait_for_timeout(1000);return pg
get=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
def go(pg,n=5):
    pg.click('#cur');pg.wait_for_selector('.arn.p2');pg.click(f'[data-p="{n}"]');pg.wait_for_timeout(500);pg.click('#gV');pg.wait_for_function("!JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run.ar")
def mkrun(g=8,**k):
    r=run(g,bon={});r.update(active='Jinx',ar={'g':g,'c':'Jinx'});r.update(k);return r
box=lambda pg,s:pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}",s)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def mk(w=1600,h=900,ph=False,evo=False,**k):
        c=b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k);srv.routes(c,ev=False,ph=ph,**({'evo':True} if evo else {}))
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        c.add_init_script("window.__nzSnd=[]");return c
    pas=lambda pg,g:(lambda r:r['log'][0]['r']=='V' and sum(l['r']=='V' for l in r['log'])==g and r['wins']==g)(get(pg))
    ferme="document.getElementById('ov').hidden"
    # 2e place (nom, « a survécu », Continuer) et 1re place (la carte et la couronne vont au petit message), 3 tailles PC et téléphone
    for w,h,ph in ((1280,720,0),(1920,1080,0),(2560,1440,0),(1280,577,1)):
        for pl in (2,1):
            t=f'{w}x{h} place {pl} : ';c=mk(w,h,bool(ph));pg=boot(c,mkrun(nick={'Jinx':'WWWWWWWWWWWWWWWW'} if w==1280 else {}))
            go(pg,pl);r=get(pg);l=r['log'][0];ok(t+'enregistré avant la scène',l['r']=='V' and l['pl']==pl and 'ar' not in r and 'Jinx' in r['team'])
            pg.wait_for_selector('.arn.f-w',timeout=15000);pg.wait_for_timeout(700);ok(t+'pas de texte trop tôt',pg.locator('.adt').count()==0 and pg.locator('.plq').count()==0)
            if pl==2:
                pg.wait_for_selector('#adOk',timeout=60000);pg.wait_for_timeout(1300);pg.screenshot(path=f'{O}{w}-2.png')
                x=pg.inner_text('.adt').lower().replace('\n',' ').strip();ok(t+'texte '+x,x.endswith('a survécu') and 'place' not in x);z=box(pg,'.adt h2');q=box(pg,'#adOk')
                ok(t+'dans l écran',z[0]>=0 and z[2]<=w and z[1]>0 and q[3]<=h and box(pg,'.adt')[3]<=q[1]+1);pg.click('#adOk')
            else:
                pg.wait_for_selector('.plq',timeout=60000);pg.wait_for_timeout(2200);pg.screenshot(path=f'{O}{w}-1.png');q=box(pg,'#bOk');z=box(pg,'.pcd');k=box(pg,'.plq .cr')
                ok(t+'petit message dans l écran',q[3]<=h and z[0]>=0 and z[1]>=0 and z[3]<=h and k[1]>=0);ok(t+'arène derrière',pg.locator('.arfond').count()==1);ok(t+'une seule carte et une seule couronne',pg.locator('.pcd').count()==1 and pg.locator('.plq .cr').count()==1)
                ok(t+'relance gagnée',r['rerolls']==3);pg.click('#bOk')
            pg.wait_for_function(ferme,timeout=15000);pg.wait_for_timeout(700);ok(t+'retour à la montagne',pg.locator('.arfond').count()==0);c.close()
    # clic pour passer, à plusieurs moments ; une seule victoire comptée
    for pl,att in ((2,300),(2,1500),(1,300),(1,2500)):
        c=mk();pg=boot(c,mkrun(shiny={'Jinx':1}));go(pg,pl);pg.wait_for_selector('.arn.f-w',timeout=15000);pg.wait_for_timeout(att);pg.mouse.click(300,300);t=f'passe place {pl} à {att} : '
        try:pg.wait_for_selector('#adOk' if pl==2 else '.plq',timeout=6000);ok(t+'fin affichée',1)
        except Exception:ok(t+'fin affichée',0)
        pg.wait_for_timeout(1500);pg.mouse.click(300,300);pg.keyboard.press('Escape') if pl==2 else 0;pg.wait_for_timeout(200)
        ok(t+'rien ne ferme tout seul',not pg.evaluate(ferme) if pl==2 else True)
        if pl==2:ok(t+'un seul bouton',pg.locator('#adOk').count()==1);pg.keyboard.press('Enter')
        elif pg.locator('#bOk').count():pg.click('#bOk')
        pg.wait_for_function(ferme,timeout=15000);ok(t+'une seule victoire',pas(pg,8));c.close()
    # page fermée pendant la scène, mouvements réduits, images et couronne manquantes, téléphone en veille
    for pl in (1,2):c=mk();pg=boot(c,mkrun());go(pg,pl);pg.wait_for_selector('.arn.f-w',timeout=15000);pg.reload();pg.wait_for_timeout(1200);ok(f'rechargement place {pl}',pas(pg,8) and get(pg)['log'][0]['r']=='V');c.close()
    c=mk(reduced_motion='reduce');pg=boot(c,mkrun());go(pg,2);pg.wait_for_timeout(700);ok('mouvements réduits : direct',pg.evaluate(ferme) and pas(pg,8));c.close()
    for pl in (1,2):
        c=mk();c.route('**/skins/**',lambda q:q.abort());c.route('**/art/**',lambda q:q.abort());c.route('**/couronne.webp',lambda q:q.abort());pg=boot(c,mkrun());go(pg,pl);pg.wait_for_selector('#adOk,#bOk',timeout=60000);pg.wait_for_timeout(1200);pg.click('#adOk,#bOk');pg.wait_for_function(ferme,timeout=15000);ok(f'images manquantes place {pl}',pas(pg,8));c.close()
    # suites : capture (game 9), évolution (3e victoire), sommet (game 50)
    c=mk();pg=boot(c,mkrun(g=9));go(pg,2);pg.wait_for_selector('#adOk',timeout=60000);pg.click('#adOk');pg.wait_for_timeout(2500);pg.screenshot(path=O+'capture.png');ok('capture après la scène',not pg.evaluate(ferme));c.close()
    r=mkrun();n=0
    for l in r['log']:
        if l['c']=='Jinx':
            n+=l['r']=='V'
    r['pb']['Jinx']=2-n;c=mk(evo=True);pg=boot(c,r);go(pg,2);pg.wait_for_selector('#adOk',timeout=60000);pg.click('#adOk');pg.wait_for_timeout(3500);pg.screenshot(path=O+'evolution.png');ok('évolution après la scène',not pg.evaluate(ferme) and pg.locator('.f-w').count()==0);c.close()
    c=mk();pg=boot(c,mkrun(g=50));go(pg,1);pg.wait_for_selector('#adOk,#bOk',timeout=60000);pg.wait_for_timeout(1500);pg.click('#adOk,#bOk');pg.wait_for_timeout(5000);pg.screenshot(path=O+'sommet.png');ok('sommet après la scène',pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('nuzlocke-arena-v2'));return !s.run||!!s.run.done||!!s.run.over||!!document.querySelector('.som,.fin,.over')||!document.getElementById('ov').hidden})()"));c.close()
    # sons : ceux de la scène, plus les anciens jingles
    for pl,s in ((2,'ar-sort'),(1,'ar-roi')):
        c=mk();pg=boot(c,mkrun());go(pg,pl);pg.wait_for_selector('.arn.f-w',timeout=15000);pg.wait_for_timeout(800);z=[str(x) for x in pg.evaluate("window.__nzSnd")];ok(f'son {s} '+str(z[-4:]),any(s in x for x in z) and not any(x in("win","top") for x in z));c.close()
    ok('hors connexion : sons dans la liste',"'ar-sort','ar-roi'" in open(R+'/sw.js').read())
    ok('aucune erreur '+str(E[:3]),not E);b.close()
print('t_victoire : %d/%d'%(N[1],N[0]))
