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
    FIN=float(os.environ.get('NZT','24.6'));N=int(FIN*30);K=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','3,4.5,6,7.5,8.2,9,10.5,12').split(',')};d=f'{O}/sac{"-"+_A[2] if len(_A)>2 and _A[2]!="tel" else ""}{"-tel" if TEL else ""}';subprocess.run(["rm","-rf",d]);os.makedirs(d)
    o=lambda k:f'.zkI[data-k="{k}"]';h=lambda c:f'.zkH[data-h="{c}"] .pnw'
    CL={float(a):b for a,b in (z.split('=',1) for z in os.environ['NZC'].split(';'))} if os.environ.get('NZC') else {3:h('Brand'),4.6:'#zkU',7.4:o('ent3'),8.8:h('Yasuo'),10:h('Leona'),11.4:'#zkU',14.2:o('cad1'),15.6:h('Garen'),17:o('choc3'),18.6:'#zkU',21.6:o('bouclier'),23.2:'#zkQ'};CL={k:(o(v[2:]) if v[:2]=='o:' else h(v[2:]) if v[:2]=='h:' else v) for k,v in CL.items()};CL={int(k*30):v for k,v in CL.items()}
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i==(8 if MODE=='film' else 2):pg.evaluate('window.__E(`openZak(()=>{close();render()},'+os.environ.get('NZM','0')+')`)')
        if 8<i<60:pg.wait_for_timeout(40)
        if i in CL:pg.click(CL[i],force=True,timeout=3000)
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
