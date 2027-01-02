import sys,json,re;R='/home/claude/nuzlol---arena';sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
def ck(n,a,b):print('ok ' if a==b else 'KO ',n,a if a!=b else '')
with sync_playwright() as p:
  b=p.chromium.launch()
  for TEL,(W,H) in((1,(852,393)),(1,(915,412))):
    print('---',W,H);c=b.new_context(viewport={'width':W,'height':H},service_workers='block',has_touch=bool(TEL),is_mobile=bool(TEL));srv.routes(c,evo=True,ph=bool(TEL));c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');r=run(14);r.pop('ev');r['team']=r['team'][:4];r['obj']={'filet1':1,'filet2':1};r['bon']={}
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200)
    print([f.url for f in pg.frames]);F=pg.frames[-1];pw=pg
    class Q:
        def __getattr__(s,k):return getattr(pw if k in('wait_for_timeout','screenshot') else F,k)
    pg=Q()
    pg.evaluate("__E(`$('ov').hidden=true;openNet('filet1',()=>{close();render()})`)");pg.wait_for_timeout(500)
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
    (pg.tap if TEL else pg.hover)('.ntV');pg.wait_for_timeout(350);z=pg.evaluate("(()=>{const e=document.querySelector('.ntB2'),a=e.getBoundingClientRect();return[getComputedStyle(e).visibility,a.left>=0&&a.right<=innerWidth&&a.bottom<innerHeight]})()");ck('bulle',z,['visible',True]);pg.screenshot(path=f'/tmp/filet/bulle{W}.png')
    (pg.tap if TEL else pg.click)('.ntc[data-c=Amumu]');pg.wait_for_timeout(200);pg.locator('#ntU').click();pg.wait_for_selector('.ntR.in',timeout=25000)
    s=json.loads(pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run'];ck('recrue',[len(s['team']),s['team'][-1] in('Akali','Annie','Amumu'),s['obj'],s['log'][0]['c']==s['team'][-1]],[5,True,{'filet2':1},True])
    ck('affichee',pg.evaluate("document.querySelector('.ntR .tn').textContent"),pg.evaluate("n=>__E('nm(\"'+n+'\")')",s['team'][-1]));pg.click('#ntK');pg.wait_for_timeout(2500);ck('retour',pg.evaluate("document.getElementById('ov').hidden"),True)
    for fi in('net','cran','recul'):
      for n in(0,1,2):
        pg.evaluate("a=>{window.__ntFin=a[0];__E(`if(!window.__np)window.__np=ntPrend;ntPrend=(k,L)=>({c:L[${a[1]}],camp:false});close();openNet('filet1',()=>{close();render()})`)}",[fi,n]);pg.wait_for_timeout(300)
        pg.evaluate("['Zed','Ziggs','Zyra'].forEach(c=>document.querySelector('.ntc[data-c='+c+']').click())");pg.wait_for_timeout(400);pg.evaluate("document.getElementById('ntU').click()");pg.wait_for_selector('.ntR.in',timeout=25000)
        z=pg.evaluate("(()=>{const p=document.querySelector('.pris'),a=p.getBoundingClientRect();return[p.dataset.c,Math.abs(a.left+a.width/2-innerWidth/2)<3,a.top>=0,a.bottom<document.querySelector('.ntR').getBoundingClientRect().top+8]})()");ck(f'roulette {fi} {n}',z,[['Zed','Ziggs','Zyra'][n],True,True,True])
    pg.evaluate("__E(`ntPrend=window.__np;close()`)")
    for pl,w in((6,False),(5,True),(1,True)):ck(f'place {pl}',pg.evaluate(f"__E(`S.run.log.find(l=>l.r!=='C').pl={pl};ntOk(S.run,'filet2')`)"),w)
    c.close()
