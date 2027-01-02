# filme l'écran des filets dans le vrai jeu, horloge pilotée. python3 film.py film|vues filet1|filet2 [sac] [camp] [neige] [tel] ; montage : tools/victoire/montage.py
# NZC = actions 'temps=cible' ; cibles : t:Lux (taper le nom puis Entrée), c:Lux (toucher dans la liste), l:M (lettre), g:Sett>1 (glisser vers la case 1), G:0>2 (d'une case à l'autre), ~sélecteur (survol), sinon sélecteur. NZT = durée, NZV = instants des vues, NZPRIS = champion tiré
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE,K=_A[1:3];TEL='tel' in _A;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/filet');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
D1='2=t:Lux;4=l:S;5.4=c:Sett;7=t:Mordekaiser;9=#ntU;18=#ntK';D2='2=l:M;3.6=c:Mordekaiser;6=#ntU;13=#ntK'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');r=run(34 if 'neige' in _A else 14);r.pop('ev');r['or']=9;r['bon']={};r['rerolls']=1;r['obj']={K:1,'choc1':2,'cad1':1,'piment':1};r['dead']=[{'c':'Ahri','t':'x','h':5}]
    if 'camp' not in _A:r['team']=r['team'][:4]
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.evaluate("window.__E(`$('ov').hidden=true;$('ovBody').className='';$('ovBody').innerHTML='';VOY.on=0;render(true)`)");pg.mouse.click(5,5);pg.evaluate("document.fonts.load('700 28px Cinzel')")
    if os.environ.get('NZPRIS'):pg.evaluate("n=>window.__E(`{const o=pick;ntPrend=(k,L)=>{const r=S.run,c=k==='filet1'?'${n}':L[0],camp=r.team.length>=MAXT;delete r.obj[k];(r.build=r.build||{})[c]=drawBuild(c);(camp?resv(r):r.team).push(c);save();return{c,camp}}}`)",os.environ['NZPRIS'])
    if os.environ.get('NZFIN'):pg.evaluate('f=>window.__ntFin=f',os.environ['NZFIN'])  # net, cran ou recul
    pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0")
    N=int(float(os.environ.get('NZT','24'))*30);KF=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','1.5,8').split(',')};d=f'{O}/{K}{"-"+os.environ["NZNOM"] if os.environ.get("NZNOM") else ""}{"-tel" if TEL else ""}';subprocess.run(["rm","-rf",d]);os.makedirs(d)
    X=[(float(a),v) for a,v in (z.split('=',1) for z in (os.environ.get('NZC') or (D1 if K=='filet1' else D2)).split(';') if z)]
    if 'sac' in _A:X=[(1.8,f'.zkI[data-k={K}]'),(3.4,'#zkU')]+[(a+4.5,v) for a,v in X]
    M0=[W*.55,H*.9];A=M0;cib=None;ty=None;drag=None
    for i in range(N):
        pg.evaluate("__step(1000/30)");t=i/30
        if i==3:pg.evaluate("s=>window.__E(s)","openZak(()=>{close();render()})" if 'sac' in _A else f"openNet('{K}',()=>{{close();render()}})")
        if 3<i<40:pg.wait_for_timeout(30)
        if ty:
            q,n=ty;n-=1
            if n%3==0:
                if q:pg.keyboard.type(q[0]);q=q[1:]
                else:pg.keyboard.press('Enter');q=None
            ty=(q,n) if q is not None else None
        elif X and t>=X[0][0]-.45:
            T,v=X[0];sel='#ntq' if v[:2]=='t:' else f'.ntc[data-c="{v[2:]}"]' if v[:2]=='c:' else f'.ntA [data-l={v[2:]}]' if v[:2]=='l:' else f'.ntc[data-c="{v[2:].split(">")[0]}"]' if v[:2]=='g:' else f'.ntP:nth-child({int(v[2])+1}) .pnw' if v[:2]=='G:' else v.lstrip('~')
            if cib is None and not pg.query_selector(sel+':not(:disabled)'):X=[(a+1/30,z) for a,z in X]
            else:
                if cib is None:A=M0
                if drag is None:z=pg.locator(sel).first.bounding_box();cib=(z['x']+z['width']/2,z['y']+z['height']/2)
                u=min(1,(t-T+.45)/.45);u=u*u*(3-2*u);M0=[A[0]+(cib[0]-A[0])*u,A[1]+(cib[1]-A[1])*u]
                if drag is None and not TEL:pg.mouse.move(*M0);MODE=='film' and pg.evaluate("z=>window.__cur(z[0],z[1],z[2])",[*M0,t>=T])
                if t>=T and v[0]=='~':X.pop(0);cib=None
                elif t>=T and v[:2] in('g:','G:'):
                    if drag is None:pg.mouse.down();z=pg.locator('.ntP').nth(int(v.split('>')[1])).bounding_box();drag=[i,M0[:],(z['x']+z['width']/2,z['y']+z['height']/2)]
                    u=min(1,(i-drag[0])/20);u=u*u*(3-2*u);M0=[drag[1][k]+(drag[2][k]-drag[1][k])*u for k in(0,1)];cib=M0[:];pg.mouse.move(*M0);MODE=='film' and pg.evaluate("z=>window.__cur(z[0],z[1],1)",M0)
                    if i-drag[0]>=24:pg.mouse.up();drag=None;X.pop(0);cib=None
                elif t>=T:
                    (pg.evaluate("s=>document.querySelector(s).click()",sel) if TEL and v[:2]!='t:' else pg.mouse.click(*cib));X.pop(0);cib=None
                    if v[:2]=='t:':ty=(v[2:5].lower(),4)
        if i in KF:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    if X:print('actions restantes',X)
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(d,N,pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')")[:0]);b.close()
