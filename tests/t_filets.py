# Les deux filets (02/01/2027) : glisser, clic, bulle « vaincus », roulette (3 fins x 3 champions), filet au-dessus des cartes, sac, camp, 6e place ; 2 tailles PC, 2 téléphones
import sys,json,os,srv
from playwright.sync_api import sync_playwright
srv.serve();R=srv.ROOT;ok=fail=0
T5=['Garen','Yasuo','Leona','Jinx','Brand']
def run(w):return {'n':1,'start':'x','f2':1,'ev2':1,'or':5,'obj':{},'team':T5[:],'dead':[{'c':'Ahri','t':'x','h':2}],'active':'Garen','wins':w,'losses':0,'caps':w//3,'camps':[10,20,30,40],'log':[{'c':T5[i%4],'r':'V','t':'x','h':w-i,'pl':2} for i in range(w)],'build':{c:'AP' for c in T5},'rerolls':1,'top1':0,'bon':{}}
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
def ck(n,a,b):
    global ok,fail
    if a==b:ok+=1
    else:fail+=1;print('ÉCHEC :',W,n,a,'au lieu de',b,flush=True)
with sync_playwright() as p:
  b=p.chromium.launch()
  for TEL,(W,H) in((0,(1600,900)),(0,(1280,720)),(1,(852,393)),(1,(915,412))):
    c=b.new_context(viewport={'width':W,'height':H},service_workers='block',has_touch=bool(TEL),is_mobile=bool(TEL));srv.routes(c,evo=True,ph=bool(TEL));c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    pg=c.new_page();pg.on('pageerror',lambda e:ck('erreur JS',str(e),''));pg.goto('http://127.0.0.1:8765/index.html');r=run(14);r.pop('ev',0);r['team']=r['team'][:4];r['obj']={'filet1':1,'filet2':1};r['bon']={}
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200)
    F=pg.frames[-1];pw=pg
    class Q:
        def __getattr__(s,k):return getattr(pw if k in('wait_for_timeout','screenshot','mouse') else F,k)
    pg=Q()
    pg.evaluate("__E(`$('ov').hidden=true;openNet('filet1',()=>{close();render()})`)");pg.wait_for_timeout(500)
    HAUT="(()=>{const i=document.querySelector('.ntN').getBoundingClientRect(),y=Math.min(...[...document.querySelectorAll('.ntK .pnw,.ntS>.ntP .pnw')].filter(e=>getComputedStyle(e.parentNode).visibility!=='hidden').map(e=>e.getBoundingClientRect().top));return[i.top>=0,i.bottom<=y]})()"
    S=lambda:pg.evaluate("[...document.querySelectorAll('.ntS .ntP')].map(p=>p.dataset.c)")
    cen=lambda s,n=0:(lambda z:(z['x']+z['width']/2,z['y']+z['height']/2))(pg.locator(s).nth(n).bounding_box())
    cd=c.new_cdp_session(pw)
    def drag(a,z):
        if TEL:
            T=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':q[0],'y':q[1]}] if q else []})
            T('touchStart',a)
            for i in range(1,13):T('touchMove',(a[0]+(z[0]-a[0])*i/12,a[1]+(z[1]-a[1])*i/12));pg.wait_for_timeout(16)
            T('touchEnd',None)
        else:pg.mouse.move(*a);pg.mouse.down();pg.mouse.move(*z,steps=12);pg.mouse.up()
        pg.wait_for_timeout(350)
    A=lambda n:cen(f'.ntc[data-c={n}]');P=lambda i:cen('.ntS .ntP',i)
    drag(A('Akali'),P(2));ck('liste -> case 3',S(),['','','Akali'])
    drag(A('Annie'),P(0));ck('liste -> case 1',S(),['Annie','','Akali'])
    drag(P(0),P(2));ck('echange',S(),['Akali','','Annie'])
    drag(P(0),P(1));ck('vers case vide',S(),['','Akali','Annie'])
    drag(A('Amumu'),P(1));ck('remplace',S(),['','Amumu','Annie'])
    drag(A('Amumu'),P(0));ck('deja pris : deplace',S(),['Amumu','','Annie'])
    drag(P(0),(W*.3,H*.5));ck('hors des cases : retire',S(),['','','Annie'])
    if not TEL:drag(A('Garen') if pg.locator('.ntc[data-c=Garen]').is_visible() else A('Aatrox'),(W*.5,H*.97));ck('lache ailleurs',S(),['','','Annie'])
    else:
        y=pg.evaluate("document.querySelector('.ntG').scrollTop");a=A('Anivia');drag(a,(a[0],a[1]-120));pg.wait_for_timeout(400);ck('glisser vers le haut fait defiler',[pg.evaluate("document.querySelector('.ntG').scrollTop")>y,S()],[True,['','','Annie']]);pg.evaluate("document.querySelector('.ntG').scrollTop=0")
    (pg.tap if TEL else pg.click)('.ntc[data-c=Akali]');pg.wait_for_timeout(300);ck('clic',S(),['Akali','','Annie'])
    (pg.tap if TEL else pg.hover)('.ntV');pg.wait_for_timeout(900);z=pg.evaluate("(()=>{const e=document.querySelector('.ntB2'),a=e.getBoundingClientRect();return[getComputedStyle(e).visibility,a.left>=0&&a.right<=innerWidth&&a.bottom<innerHeight]})()");ck('bulle',z,['visible',True]);None
    ck('filet au-dessus, choix',pg.evaluate(HAUT),[True,True]);(pg.tap if TEL else pg.click)('.ntc[data-c=Amumu]');pg.wait_for_timeout(200);pg.locator('#ntU').click();pg.wait_for_selector('.ntR.in',timeout=25000)
    s=json.loads(pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run'];ck('recrue',[len(s['team']),s['team'][-1] in('Akali','Annie','Amumu'),s['obj'],s['log'][0]['c']==s['team'][-1]],[5,True,{'filet2':1},True])
    ck('affichee',pg.evaluate("document.querySelector('.ntR .tn').textContent"),pg.evaluate("n=>__E('nm(\"'+n+'\")')",s['team'][-1]));pg.click('#ntK');pg.wait_for_timeout(2500);ck('retour',pg.evaluate("document.getElementById('ov').hidden"),True)
    for fi in('net','cran','recul'):
      for n in(0,1,2):
        pg.evaluate("a=>{window.__ntFin=a[0];__E(`if(!window.__np)window.__np=ntPrend;ntPrend=(k,L)=>({c:L[${a[1]}],camp:false});close();openNet('filet1',()=>{close();render()})`)}",[fi,n]);pg.wait_for_timeout(300)
        pg.evaluate("['Zed','Ziggs','Zyra'].forEach(c=>document.querySelector('.ntc[data-c='+c+']').click())");pg.wait_for_timeout(400);pg.evaluate("document.getElementById('ntU').click()");pg.evaluate("h=>{window.__H=[0,0];const f=()=>{const N=document.querySelector('.ntN');if(!N)return;if(N.firstElementChild.style.transform){window.__H[0]++;if(!eval(h).every(x=>x))window.__H[1]++}if(!document.querySelector('.ntM'))requestAnimationFrame(f)};f()}",HAUT);pg.wait_for_selector('.ntR.in',timeout=25000)
        z=pg.evaluate("(()=>{const p=document.querySelector('.pris'),a=p.getBoundingClientRect();return[p.dataset.c,Math.abs(a.left+a.width/2-innerWidth/2)<3,a.top>=0,a.bottom<document.querySelector('.ntR').getBoundingClientRect().top+8]})()");H=pg.evaluate('window.__H');ck(f'filet au-dessus {fi} {n}',[H[0]>20,H[1]],[True,0]);ck(f'roulette {fi} {n}',z,[['Zed','Ziggs','Zyra'][n],True,True,True])
    pg.evaluate("__E(`ntPrend=window.__np;close()`)")
    for pl,w in((6,False),(5,True),(1,True)):ck(f'place {pl}',pg.evaluate(f"__E(`S.run.log.find(l=>l.r!=='C').pl={pl};ntOk(S.run,'filet2')`)"),w)
    # depuis le sac : filet d'or, cordée pleine = camp ; croix = objet gardé ; dernier de la game = inutile
    def sac(pl,team):
        r=run(14);r['obj']={'filet1':1,'filet2':1};r['team']=T5[:team];r['log'][0]['pl']=pl;pg.evaluate("r=>__E(`S.run=${JSON.stringify(r)};save();close();render();openZak(()=>{close();render()})`)",r);pg.wait_for_timeout(500)
        if pg.locator('.zkI[data-k=filet2].on').count()==0:pg.click('.zkI[data-k=filet2]');pg.wait_for_timeout(300)
    SV=lambda:json.loads(pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run']
    sac(6,5);ck('6e : inutile',pg.locator('#zkU:not([disabled])').count(),0);ck('6e : gardé',SV()['obj'],{'filet1':1,'filet2':1})
    sac(1,5);pg.click('#zkU');pg.wait_for_selector('.filx',timeout=9000);pg.wait_for_timeout(1500);ck('un seul',pg.locator('.ntS .ntP').count(),1);ck('grisés',pg.evaluate("['Garen','Brand','Ahri','Zed'].map(c=>document.querySelector('.ntc[data-c='+c+']').disabled)"),[True,True,True,False])
    pg.click('#zkQ');pg.wait_for_selector('.zk:not(.filx)',timeout=9000);pg.wait_for_timeout(1500);ck('croix : gardé',SV()['obj'],{'filet1':1,'filet2':1})
    if pg.locator('.zkI[data-k=filet2].on').count()==0:pg.click('.zkI[data-k=filet2]');pg.wait_for_timeout(300)
    pg.click('#zkU');pg.wait_for_selector('.filx',timeout=9000);pg.wait_for_timeout(1500);pg.evaluate("document.querySelector('.ntc[data-c=Zyra]').click()");pg.wait_for_timeout(300);ck("filet d'or au-dessus",pg.evaluate('h=>new Promise(r=>{document.getElementById("ntU").click();setTimeout(()=>r(eval(h)),800)})',HAUT),[True,True]);s=SV();ck('camp',[len(s['team']),'Zyra' in json.dumps({k:v for k,v in s.items() if k not in('log','build')}),s['obj'],s['log'][0].get('camp')],[5,True,{'filet1':1},1])
    pg.wait_for_selector('.ntR.in',timeout=9000);ck('texte',pg.evaluate("document.querySelector('.ntR .tp').textContent"),'t’attend au camp de base');pg.click('#ntK');pg.wait_for_selector('.zk:not(.filx)',timeout=9000);pg.wait_for_timeout(600);ck('plus de filet d’or',pg.locator('.zkI[data-k=filet2]').count(),0)
    L=pg.evaluate("__E(`(()=>{const o=new Set;for(let i=0;i<400;i++){etal().forEach(k=>o.add(k));pactOffers(S.run).forEach(x=>o.add(x.k))}return['filet1','filet2'].map(k=>o.has(k))})()`)");ck('marchand ou pacte',L,[True,True])
    c.close()

print(ok,'ok',fail,'échec(s)');sys.exit(1 if fail else 0)
