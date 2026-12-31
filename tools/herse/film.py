# filme l'entrée (la herse tombe), la défaite et le bouclier dans le vrai jeu, horloge pilotée. python3 film.py entree|defaite|bouclier... ; sorties dans $NZSHOTS, puis tools/victoire/montage.py (PISTE = sons à essayer)
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));VS=sys.argv[1:];W,H=1600,900
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/herse');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for V in VS:
        r=run(8,bon={'bouclier':1} if V=='bouclier' else {});r.pop('ev');r['active']='Jinx'
        if V!='entree':r['ar']={'g':8,'c':'Jinx'}
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True)
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);pg.mouse.click(5,5);pg.wait_for_timeout(300)
        pg.click('#cur');pg.wait_for_selector('.arn.p1' if V=='entree' else '.arn.p2 .st',timeout=5000);pg.wait_for_timeout(1500)
        if V!='entree':pg.click('.st[data-p="5"]');pg.wait_for_timeout(1500)
        BT='#gE' if V=='entree' else '#gV';pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()')
        PRE=60 if V=='entree' else 20;IMP=PRE if V=='entree' else PRE+17;N=IMP+int({'entree':5,'defaite':8.6,'bouclier':11.6}[V]*30)
        d=f'{O}/{V}';subprocess.run(['rm','-rf',d]);os.makedirs(d);z=pg.locator(BT).bounding_box();cx,cy=z['x']+z['width']/2,z['y']+z['height']/2
        for i in range(N):
            if i==PRE:pg.evaluate("s=>document.querySelector(s).click()",BT)
            u=max(0,min(1,(i-PRE+20)/14));u=u*u*(3-2*u);pg.evaluate("([x,y,d,h])=>{__cur(x,y,d);document.getElementById('__c').style.display=h?'':'none';__step(1000/30)}",[W*.62+(cx-W*.62)*u,H*.6+(cy-H*.6)*u,int(PRE-3<=i<PRE+1),int(i<PRE+10)])
            open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
        json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(V,N,PRE,[(s,round((t-V0)/1000,2)) for s,t in pg.evaluate('__log')],flush=True);c.close()
    b.close()
