# filme le sac ouvert dans le vrai jeu, horloge pilotée. python3 film.py film|vues [tel] ; [neige] ; montage : tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE=sys.argv[1];TEL='tel' in _A;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/sac');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');n=4;NE='neige' in _A;r=run(14);r.pop('ev');r['or']=17;r['bon']={'bouclier':1};r['rerolls']=2
    r['obj']={'choc1':2,'choc3':1,'cad1':1,'ent1':1,'ent3':1,'filet1':1,'piment':1,'boussole':1};r['idle']={'Garen':3,'Yasuo':1,'Leona':8,'Jinx':0,'Brand':2};r['fz']={'Yasuo':1,'Brand':2,'Jinx':1}
    if 'plein' in _A:r['obj']={k:1+i%3 for i,k in enumerate('choc1 choc2 choc3 cad1 cad2 cad3 ent1 ent2 ent3 filet1 filet2 fil tente piment boussole'.split())};r['bon']={k:1 for k in 'bouclier grace choix stratege etendard'.split()}
    if 'vide' in _A:r['obj']={};r['bon']={};r['rerolls']=0
    if 'ko' in _A:r['ko']={'Brand':1};r['obj']['choc2']=1
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);print('rechargement au sommet :',pg.evaluate("!!document.querySelector('.smt')"));pg.evaluate("window.__E(`$('ov').hidden=true;$('ovBody').className='';$('ovBody').innerHTML='';VOY.on=0;render(true)`)");pg.mouse.click(5,5);pg.evaluate("document.fonts.load('700 28px Cinzel')");pg.wait_for_timeout(300)
    pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0")
    FIN=float(os.environ.get('NZT','31.5'));N=int(FIN*30);K=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','3,4.5,6,7.5,8.2,9,10.5,12').split(',')};d=f'{O}/sac{"-"+_A[2] if len(_A)>2 and _A[2]!="tel" else ""}{"-tel" if TEL else ""}';subprocess.run(["rm","-rf",d]);os.makedirs(d)
    # actions : 'temps=~cible' survol, 'temps=cible' clic ; la souris (dessinée) glisse vers chaque cible. cibles : o:objet, h:champion ou sélecteur
    DEMO='2=~o:choc3;2.9=~o:ent1;3.8=~o:bouclier;5=o:choc1;6.4=h:Brand;7.8=#zkU;11=~o:cad1;12.2=o:ent1;13.8=#zkU;16.6=h:Brand;17.8=h:Leona;19.2=~o:cad1;20.4=o:cad1;21.8=#zkU;24.8=h:Leona;25.8=o:choc3;27.4=#zkU;30.6=#zkQ'
    X=[(float(a),v[0]=='~',v.lstrip('~')) for a,v in (z.split('=',1) for z in (os.environ.get('NZC') or DEMO).split(';'))];sel=lambda v:f'.zkI[data-k="{v[2:]}"]' if v[:2]=='o:' else f'.zkH[data-h="{v[2:]}"] .pnw' if v[:2]=='h:' else v
    if not TEL and MODE=='film':pg.evaluate("""()=>{const c=document.createElement('div');c.style.cssText='position:fixed;left:0;top:0;z-index:999;pointer-events:none;width:30px;height:30px;filter:drop-shadow(0 2px 3px #000)';c.innerHTML='<svg viewBox="0 0 24 24" width="30"><path d="M3 2l7 18 2.6-7.4L20 10z" fill="#fff" stroke="#111" stroke-width="1.6"/></svg>';document.body.append(c);addEventListener('pointermove',e=>c.style.transform=`translate(${e.clientX-4}px,${e.clientY-3}px)`,true)}""")
    M0=[W*.62,H*.55];pg.mouse.move(*M0);A=M0;cib=None
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i==(20 if MODE=='film' else 2):pg.evaluate('window.__E(`openZak(()=>{close();render()})`)')
        if 2<i<50:pg.wait_for_timeout(40)
        t=i/30
        if X:
            T,hov,v=X[0];g=.45
            if t>=T-g:
                if cib is None:z=pg.locator(sel(v)).bounding_box();cib=(z['x']+z['width']*.5,z['y']+z['height']*.5);A=M0
                u=min(1,(t-T+g)/g);u=u*u*(3-2*u);M0=[A[0]+(cib[0]-A[0])*u,A[1]+(cib[1]-A[1])*u];pg.mouse.move(*M0)
                if t>=T:
                    if not hov:(pg.evaluate("s=>document.querySelector(s).click()",sel(v)) if TEL else pg.mouse.click(*M0))
                    X.pop(0);cib=None
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
