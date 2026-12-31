# Défaite dans l'arène (25/12) : le champion part en cendres derrière la herse ; bouclier : c'est lui qui part en cendres, la herse se rouvre.
# Résultat enregistré avant la scène, clic pour passer, surnom long, shiny, dernier champion, mouvements réduits, 3 tailles PC + téléphone (NZFONTS, NZSHOTS)
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.argv=[R+'/tools/film/essai.py'];os.environ['NZROOT']=R
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read())
O=OUT+'/defaite-';N=[0,0];E=[]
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
    def mk(w=1600,h=900,ph=False,**k):
        c=b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k);srv.routes(c,ev=False,ph=ph)
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        c.add_init_script("window.__nzSnd=[]");return c
    for w,h,ph in ((1280,720,0),(1920,1080,0),(2560,1440,0),(1280,577,1)):
        for sh in (0,1):
            t=f'{w}x{h}{" bouclier" if sh else ""} : ';c=mk(w,h,bool(ph));pg=boot(c,mkrun(bon={'bouclier':1} if sh else {},nick={'Jinx':'WWWWWWWWWWWWWWWW'} if w==1280 else {}))
            go(pg);r=get(pg);l=r['log'][0];ok(t+'enregistré avant la scène',l['r']=='D' and l['pl']==5 and 'ar' not in r and ('Jinx' in r['team'])==bool(sh))
            pg.wait_for_selector('.arn.f-d',timeout=15000);pg.wait_for_timeout(1500);pg.screenshot(path=f'{O}{w}{"b" if sh else ""}-1.png')
            ok(t+'pas de texte trop tôt',pg.locator('.adt').count()==0)
            pg.wait_for_selector('#adOk',timeout=60000);pg.wait_for_timeout(1300);pg.screenshot(path=f'{O}{w}{"b" if sh else ""}-2.png')
            x=pg.inner_text('.adt').lower().replace('\n',' ').strip();ok(t+'texte '+x,x=='sauvée' if sh else x.split()[-2:]==['est','tombée'] and 'place' not in x)
            z=box(pg,'.adt h2');q=box(pg,'#adOk');pw=pg.evaluate("()=>{const e=document.querySelector('.adt h2');return e.scrollWidth<=innerWidth}")
            ok(t+'dans l écran',pw and z[1]>0 and q[3]<=h and q[0]>=0 and q[2]<=w and box(pg,'.adt')[3]<=q[1]+1)
            fs=pg.evaluate("()=>{const e=document.querySelector('.adt h2');return parseFloat(getComputedStyle(e).fontSize)/parseFloat(getComputedStyle(document.querySelector('.adt p')||e).fontSize)}");ok(t+'nom en grand '+str(fs),sh or w==1280 or fs>1.7)
            pg.click('#adOk');pg.wait_for_timeout(500);ok(t+'retour à la montagne',pg.evaluate("document.getElementById('ov').hidden"))
            c.close()
    # clic pour passer, une seule défaite comptée, tout s'arrête
    for sh in (0,1):
        c=mk();pg=boot(c,mkrun(bon={'bouclier':1} if sh else {},shiny={'Jinx':1}));L0=get(pg)['losses'];go(pg,4);pg.wait_for_selector('.arn.f-d',timeout=15000);pg.wait_for_timeout(900);pg.mouse.click(300,300);pg.wait_for_timeout(900)
        ok('clic = passe la scène',pg.locator('#adOk').count()==1);pg.screenshot(path=f'{O}passe{sh}.png');pg.mouse.click(300,300);pg.wait_for_timeout(200);ok('un seul bouton',pg.locator('#adOk').count()==1)
        pg.keyboard.press('Escape');pg.wait_for_timeout(200);ok('Échap ne ferme pas',pg.locator('#adOk').is_visible());pg.keyboard.press('Enter');pg.wait_for_timeout(600);ok('Entrée = continuer',pg.evaluate("document.getElementById('ov').hidden"))
        r=get(pg);ok('une seule défaite',r['losses']==L0+1 and (r.get('bon') or {}).get('bouclier',0)==0);ok('cimetière',any(d['c']=='Jinx' for d in r['dead'])==(not sh));c.close()
    # page fermée pendant la scène
    c=mk();pg=boot(c,mkrun());go(pg);pg.wait_for_selector('.arn.f-d',timeout=15000);pg.reload();pg.wait_for_timeout(1200);r=get(pg);ok('rechargement : résultat gardé','Jinx' not in r['team'] and r['log'][0]['r']=='D');c.close()
    # dernier champion : la chute suit
    c=mk();pg=boot(c,mkrun(team=['Jinx']));go(pg,6);pg.wait_for_selector('.arn.f-d',timeout=15000);pg.wait_for_timeout(600);pg.mouse.click(300,300);pg.wait_for_selector('#adOk');pg.click('#adOk');pg.wait_for_timeout(2500);r=pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')");pg.screenshot(path=O+'chute.png');ok('chute après la scène',pg.evaluate("!document.getElementById('ov').hidden||!!document.querySelector('.over,.fin')||!JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run||!JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run.team.length"));c.close()
    # mouvements réduits ; victoire inchangée ; images manquantes
    c=mk(reduced_motion='reduce');pg=boot(c,mkrun());go(pg);pg.wait_for_timeout(500);ok('mouvements réduits : direct',pg.evaluate("document.getElementById('ov').hidden") and 'Jinx' not in get(pg)['team']);c.close()
    c=mk();pg=boot(c,mkrun());go(pg,2);pg.wait_for_selector('.arn.f-w',timeout=15000);ok('victoire : sa propre scène (t_victoire)',get(pg)['log'][0]['r']=='V' and pg.locator('.arn.f-d').count()==0);c.close()
    c=mk();c.route('**/skins/**',lambda q:q.abort());c.route('**/art/**',lambda q:q.abort());c.route('**/bouclier-grand.webp',lambda q:q.abort());pg=boot(c,mkrun(bon={'bouclier':1}));go(pg);pg.wait_for_selector('#adOk',timeout=60000);pg.click('#adOk');pg.wait_for_timeout(400);ok('images manquantes',pg.evaluate("document.getElementById('ov').hidden"));c.close()
    ok('aucune erreur '+str(E[:3]),not E);b.close()
print('t_defaite : %d/%d'%(N[1],N[0]))
