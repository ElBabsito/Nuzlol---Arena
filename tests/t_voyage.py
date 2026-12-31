# Le voyage (31/12) : montagne vers arène, rencontre ou camp, et retour (croix, Espace, fin de game, fin de camp) (NZFONTS, NZSHOTS)
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.argv=[R+'/tools/film/essai.py'];os.environ['NZROOT']=R
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read())
O=OUT+'/voyage-';N=[0,0];E=[]
def ok(n,x):N[0]+=1;N[1]+=bool(x);x or print('ECHEC',n)
def boot(c,r):
    pg=c.new_page();pg.on('pageerror',lambda e:E.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html');r.pop('ev',None)
    pg.evaluate("r=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))}",r);pg.reload();pg.wait_for_timeout(1000);return pg
get=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
def go(pg,n=5):
    pg.click('#cur');pg.wait_for_selector('.arn.p2');repos(pg);pg.click(f'[data-p="{n}"]');pg.wait_for_timeout(500);pg.click('#gV');pg.wait_for_function("!JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run.ar")
def repos(pg):pg.wait_for_function("!document.getElementById('voy')",timeout=20000)
def mkrun(g=8,**k):
    r=run(g,bon={});r.update(active='Jinx',ar={'g':g,'c':'Jinx'});r.update(k);return r
box=lambda pg,s:pg.evaluate("s=>{const r=document.querySelector(s).getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}",s)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def mk(w=1600,h=900,ph=False,evo=False,ev=False,**k):
        c=b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k);srv.routes(c,ev=ev,ph=ph,tr=True,**({'evo':True} if evo else {}))
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        c.add_init_script("window.__nzSnd=[]");return c
    ferme="document.getElementById('ov').hidden"
    net=lambda pg:pg.evaluate("()=>{const m=document.getElementById('mtn'),B=document.getElementById('ovBody');return !document.getElementById('voy')&&!m.style.transform&&!B.style.transform&&!B.style.willChange&&!document.body.classList.contains('voy')}")
    vue=lambda pg:pg.evaluate("()=>{const r=document.getElementById('cur').getBoundingClientRect();return r.top>0&&r.bottom<innerHeight&&r.left>0&&r.right<innerWidth}")
    for w,h,ph in ((1280,720,0),(1920,1080,0),(2560,1440,0),(1280,577,1)):
        t=f'{w}x{h} : ';c=mk(w,h,bool(ph));r=mkrun();r.pop('ar');pg=boot(c,r);a=pg.evaluate("()=>{const r=document.getElementById('cur').getBoundingClientRect();return [r.left,r.top]}")
        pg.click('#cur');pg.wait_for_function("!!document.getElementById('voy')");ok(t+'brume présente',pg.locator('#voy').count()==1)
        pg.evaluate("document.getElementById('cur').click()");[pg.keyboard.press(k) for k in ('Escape','Tab',' ','Enter')]
        # la montagne grossie couvre toujours tout l'écran
        z=[]
        for _ in range(12):
            z.append(pg.evaluate("()=>{const r=document.getElementById('mtn').getBoundingClientRect();return r.left<=.5&&r.top<=.5&&r.right>=innerWidth-.5&&r.bottom>=innerHeight-.5}"));pg.wait_for_timeout(40)
        ok(t+'aucun bord découvert',all(z));repos(pg)
        ok(t+'arrivé dans l arène, un seul écran',pg.locator('.arn.p1').count()==1 and not pg.evaluate(ferme));ok(t+'tout est remis en place',net(pg));pg.screenshot(path=f'{O}{w}-arene.png')
        pg.click('.arx');pg.wait_for_function("!!document.getElementById('voy')");repos(pg);b2=pg.evaluate("()=>{const r=document.getElementById('cur').getBoundingClientRect();return [r.left,r.top]}")
        ok(t+'retour à la même place '+str((a,b2)),pg.evaluate(ferme) and net(pg) and abs(a[0]-b2[0])<2 and abs(a[1]-b2[1])<2);pg.screenshot(path=f'{O}{w}-montagne.png')
        pg.click('#cur');repos(pg);pg.keyboard.press(' ');pg.wait_for_timeout(150);ok(t+'Espace = même retour',pg.evaluate("!!document.getElementById('voy')"));repos(pg);ok(t+'Espace referme',pg.evaluate(ferme) and net(pg))
        pg.click('#cur');repos(pg);ok(t+'on peut y retourner',pg.locator('.arn').count()==1 and not pg.evaluate(ferme));c.close()
    # fin de victoire et de défaite : retour, sur la nouvelle case
    for n in (2,5):
        c=mk();pg=boot(c,mkrun(g=8));go(pg,n);pg.wait_for_selector('#adOk',timeout=60000);pg.click('#adOk');pg.wait_for_timeout(120);ok(f'place {n} : retour en voyage',pg.evaluate("!!document.getElementById('voy')"));repos(pg)
        ok(f'place {n} : montagne, nouvelle case en vue',pg.evaluate(ferme) and net(pg) and vue(pg) and pg.inner_text('#cur').split()[-1]=='9');ok(f'place {n} : une seule game comptée',get(pg)['wins']+get(pg)['losses']==8);c.close()
    # un écran suit : la brume, sans revoir la montagne entre les deux
    def suite(nom,r,n,cl,evo=False):
        c=mk(evo=evo);pg=boot(c,r);go(pg,n);pg.wait_for_selector('#adOk',timeout=60000);pg.click('#adOk');vu=[]
        for _ in range(60):
            vu.append(tuple(pg.evaluate("()=>[!!document.getElementById('voy'),document.getElementById('ov').hidden,document.getElementById('ovBody').classList[0]]")));pg.wait_for_timeout(50)
        try:pg.wait_for_function("!document.getElementById('voy')&&!document.getElementById('ov').hidden",timeout=20000);vu.append((False,False,pg.evaluate("document.getElementById('ovBody').classList[0]")))
        except Exception:pass
        ok(f'{nom} : dans la brume, sans montagne nue',vu[0][0] and not any(not v and h for v,h,_ in vu) and vu[-1][2]==cl and net(pg));pg.screenshot(path=f'{O}{nom}.png');c.close()
    r=mkrun();k=sum(l['c']=='Jinx' and l['r']=='V' for l in r['log']);r['pb']['Jinx']=2-k
    suite('capture',mkrun(g=9),2,'sel');suite('evolution',r,2,'escr',True);suite('sommet',mkrun(g=50),2,'plq');suite('chute',mkrun(team=['Jinx']),6,'plq');suite('camp',mkrun(g=10,caps=3,reserve=['Ahri','Lux'],camps=[]),2,'cscr')
    # capture en attente au clic : direct ; rechargement en plein voyage ; mouvements réduits
    c=mk();r=mkrun(g=10,caps=2);r.pop('ar');pg=boot(c,r);ok('capture en attente : ouverte sans voyage',not pg.evaluate(ferme) and not pg.evaluate("!!document.getElementById('voy')"));c.close()
    c=mk();r=mkrun();r.pop('ar');pg=boot(c,r);L=len(get(pg)['log']);pg.click('#cur');pg.wait_for_timeout(300);pg.reload();pg.wait_for_timeout(1200);ok('rechargement en plein voyage',net(pg) and len(get(pg)['log'])==L);c.close()
    c=mk(reduced_motion='reduce');r=mkrun();r.pop('ar');pg=boot(c,r);pg.click('#cur');pg.wait_for_timeout(100);ok('mouvements réduits : direct',not pg.evaluate("!!document.getElementById('voy')") and pg.locator('.arn').count()==1);pg.click('.arx');pg.wait_for_timeout(100);ok('mouvements réduits : fermé',pg.evaluate(ferme));c.close()
    # rencontre : la case mène à la rencontre, puis retour à la montagne, case éveillée, et c'est le joueur qui va à l'arène
    for w,h,ph in ((1600,900,0),(1280,577,1)):
        for bt in ('#pNo','#pOk'):
            c=mk(w,h,bool(ph),ev=True);r=mkrun(g=8);r.pop('ar');r.pop('ev',None);pg=boot(c,r);pg.wait_for_selector('.evstep');t=f'{w} {bt} : ';pg.evaluate("document.getElementById('cur').click()");pg.wait_for_timeout(100);repos(pg);ok(t+'la case mène d abord au pacte',pg.locator('#pNo').count()==1 and net(pg))
            pg.click(bt);pg.wait_for_function(ferme,timeout=15000);repos(pg);ok(t+'retour à la montagne',net(pg) and pg.locator('.evstep').count()==0 and pg.locator('#cur.pret').count()==1 and vue(pg));pg.wait_for_timeout(2500);ok(t+'rien ne s ouvre tout seul',pg.evaluate(ferme))
            pg.click('#cur');pg.wait_for_timeout(100);repos(pg);ok(t+'un clic, et c est l arène',pg.locator('.arn.p1').count()==1 and pg.evaluate("document.getElementById('ov').hidden")==False);c.close()
    c=mk(ev=True);r=mkrun(g=11);r.pop('ar');r.pop('ev',None);r['camps']=[10];r['caps']=3;pg=boot(c,r);pg.click('.evstep');pg.wait_for_timeout(100);repos(pg);pg.click('#dNo');pg.wait_for_function(ferme,timeout=15000);repos(pg);ok('défi refusé : montagne, case éveillée',pg.locator('#cur.pret').count()==1);pg.reload();pg.wait_for_timeout(1200);pg.click('#cur');pg.wait_for_timeout(100);repos(pg);ok('après rechargement : arène',pg.locator('.arn').count()==1);c.close()
    # menus : ouverts et refermés de toutes les façons
    pose="()=>{const o=document.getElementById('ov'),b=document.getElementById('ovBody');return !document.getElementById('ovG')&&!o.style.opacity&&!b.style.transform&&!b.style.opacity}"
    def calme(pg):
        try:pg.wait_for_function(pose,timeout=15000);pg.wait_for_timeout(60);return pg.evaluate(pose)
        except Exception:return False
    for w,h,ph in ((1280,720,0),(2560,1440,0),(1280,577,1)):
        c=mk(w,h,bool(ph));r=mkrun();r.pop('ar');pg=boot(c,r);t=f'menus {w} : '
        for nom,ou,fe in (('équipe','.fb[data-p=team]','.pnx'),('journal','.fb[data-p=journal]','#ovBody .close'),('options','.fb[data-p=opts]','#ovBody .close'),('médaillon','.pcm','.pnx')):
            pg.locator(ou).first.click();z=pg.evaluate("document.getElementById('ovBody').style.transform");pg.wait_for_timeout(100);z2=calme(pg) and not pg.evaluate(ferme);pg.screenshot(path=f'{O}{w}-{nom}.png');q=pg.evaluate("()=>{const r=document.getElementById('ovBody').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]}")
            ok(t+nom+' ouvert',z.startswith('scale') and z2 and q[0]>=-1 and q[2]<=w+1);pg.locator(fe).first.click();ok(t+nom+' fermé tout de suite',pg.evaluate(ferme));ok(t+nom+' : rien ne traîne',calme(pg))
        if not ph:
            for k in ('Tab','Tab','Escape','Escape','Tab',' ','Escape','Tab','Tab','Tab'):pg.keyboard.press(k);pg.wait_for_timeout(60)
            ok(t+'touches rapides',calme(pg) and not pg.evaluate(ferme) and pg.locator('#ovBody.pscr').count()==1)
        c.close()
    # camp : retour à la montagne
    c=mk();r=mkrun(g=11,camps=[],reserve=['Ahri','Lux']);r.pop('ar');r['caps']=3;pg=boot(c,r);pg.wait_for_selector('#campGo',timeout=20000);repos(pg);pg.wait_for_timeout(300);ok('camp ouvert',pg.locator('#campGo').count()==1 and net(pg));pg.screenshot(path=O+'camp.png')
    if pg.locator('#campGo').count():pg.click('#campGo');pg.wait_for_timeout(150);ok('camp : retour en voyage',pg.evaluate("!!document.getElementById('voy')"));repos(pg);ok('camp refermé',pg.evaluate(ferme) and net(pg) and get(pg)['camps']==[10])
    c.close()
    c=mk();r=mkrun();r.pop('ar');pg=boot(c,r);pg.click('#cur');repos(pg);pg.click('.arx');pg.wait_for_timeout(100);repos(pg);z=[x[0] for x in pg.evaluate("window.__nzSnd")];ok('sons '+str(z[-4:]),'va' in z and 'revient' in z and z.count('tap')==2);c.close()
    ok('hors connexion : sons dans la liste',"'va','revient'" in open(R+'/sw.js').read())
    ok('aucune erreur '+str(E[:3]),not E);b.close()
print('t_voyage : %d/%d'%(N[1],N[0]))
