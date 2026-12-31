# filme le voyage. python3 film.py film|vues arene|pacte... [tel] ; sorties dans $NZSHOTS, puis tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));MODE=sys.argv[1];VS=[v for v in sys.argv[2:] if v!='tel'];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/voy');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for V in VS:
        g={'arene':7,'pacte':8,'neige':37}[V];r=run(g,bon={});r.pop('ev')
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,ev=V=='pacte',evo=True,ph=TEL,tr=True);TEL and c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);pg.mouse.click(5,5);pg.wait_for_timeout(300)
        pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()')
        A=30;Z=A+96;N=Z+80 if V!='pacte' else A+110;K=set(range(N)) if MODE=='film' else set([A+2*i for i in range(1,21)]+[Z+2*i for i in range(1,20)])
        d=f'{O}/{V}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d);ce=lambda s:(lambda z:(z['x']+z['width']/2,z['y']+z['height']/2))(pg.locator(s).first.bounding_box());px,py=W*.72,H*.35;tx,ty=ce('#cur')
        for i in range(N):
            if i==A:pg.evaluate("document.querySelector('.evstep')?document.querySelector('.evstep').click():document.querySelector('#cur').click()")
            if i==Z-22 and V!='pacte':px,py=tx,ty;tx,ty=ce('.arx')
            if i==Z and V!='pacte':pg.evaluate("document.querySelector('.arx').click()")
            u=min(1,max(0,(i-8)/18)) if i<Z-22 or V=='pacte' else min(1,(i-Z+22)/18);u=u*u*(3-2*u);dn=A-2<=i<A+2 or (V!='pacte' and Z-2<=i<Z+2)
            pg.evaluate("([x,y,d,h])=>{__cur(x,y,d);document.getElementById('__c').style.display=h?'':'none';__step(1000/30)}",[px+(tx-px)*u,py+(ty-py)*u,int(dn),int(not TEL and not(A+6<i<Z-22) and i<Z+6)])
            if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':92})['data']))
        json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(V,N,pg.evaluate('__log'),V0);c.close()
    b.close()
