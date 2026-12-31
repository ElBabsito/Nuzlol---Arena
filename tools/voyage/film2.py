# filme les passages entre écrans et les menus. python3 film.py film|vues brume|or|rond|pan [tel] ; sorties dans $NZSHOTS, puis tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));MODE=sys.argv[1];VS=[v for v in sys.argv[2:] if v!='tel'];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/voy');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for V in VS:
        men=V in('cote','profond','filet');r=run(8 if not men else 7,bon={});r.pop('ev')
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,ev=not men,evo=True,ph=TEL,tr=True);c.add_init_script(f"window.__nzPas='{V}';window.__nzMen='{V}'");TEL and c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);pg.mouse.click(5,5);pg.wait_for_timeout(300)
        if not men:pg.click('.evstep');pg.wait_for_timeout(2500)
        A=([(26,'.fb[data-p=team]'),(84,'.pnx,#fClose'),(118,'.fb[data-p=journal]'),(170,'#ovBody .close'),(204,'.fb[data-p=opts]'),(252,'#ovBody .close')] if men else [(28,'#pNo'),(112,'#cur')]);N=A[-1][0]+(34 if men else 78)
        pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');K=set(range(N)) if MODE=='film' else set(z for a,_ in A for z in range(a+1,a+(14 if men else 60),2 if men else 6))
        d=f'{O}/{V}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d);x=W*.6;y=H*.5;k=0
        for i in range(N):
            if k<len(A):
                z=pg.locator(A[k][1]).first.bounding_box() if i>=A[k][0]-16 else None
                if z:u=1/max(1,A[k][0]-2-i) if i<A[k][0]-2 else 1;x+=(z['x']+z['width']/2-x)*u;y+=(z['y']+z['height']/2-y)*u
                if i==A[k][0]:pg.evaluate("s=>document.querySelector(s).click()",A[k][1]);k+=1
            dn=any(a-2<=i<a+2 for a,_ in A);pg.evaluate("([x,y,d,h])=>{__cur(x,y,d);document.getElementById('__c').style.display=h?'':'none';__step(1000/30)}",[x,y,int(dn),int(not TEL and (men or not(32<i<82 or 114<i<170)))])
            if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':92})['data']))
        json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(V,N,pg.evaluate('__log'),V0);c.close()
    b.close()
