# filme la sortie de l'arène dans le vrai jeu, horloge pilotée. python3 film.py film|vues NOM... [tel] ; sorties dans $NZSHOTS
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));MODE=sys.argv[1];VS=[v for v in sys.argv[2:] if v!='tel'];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/vic');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
C={'sort':(2,8,{},{}),'roi':(1,8,{},{'ev':{'g':8,'k':'pact','st':1}}),'neige':(2,36,{},{}),'defi':(3,11,{},{'ev':{'g':11,'k':'defi','st':1,'d':{'id':'fatigue','c':'Jinx','stk':'relance','lv':1}}})}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for V in VS:
        pl,g,bon,ex=C[V];r=run(g,bon=bon);r.pop('ev');r.update(active='Jinx',ar={'g':g,'c':'Jinx'},**ex);r['pb']['Jinx']=-sum(1 for l in r['log'] if l['c']=='Jinx' and l['r']=='V')
        gain=V in('roi','defi');c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,ev=gain,evo=True,ph=TEL);TEL and c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);pg.mouse.click(5,5);pg.wait_for_timeout(300)
        pg.click('#cur');pg.wait_for_timeout(1500);pg.locator('.arn.p2').count() or pg.screenshot(path=O+'/bloque.png');pg.wait_for_selector('.arn.p2 .st',timeout=4000);pg.wait_for_timeout(700);pg.click(f'.st[data-p="{pl}"]');pg.wait_for_timeout(1500)
        pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()')
        IMP=37;end=6.15 if V=='roi' else 3.9;N=IMP+int((end+(4.6 if gain else 2.6))*30);cl=IMP+int((end+3.0)*30) if gain else -1
        TT=[.8,1.3,1.6,1.9,2.1,2.3,2.5,2.7,2.9,3.2,3.6]+([3.7,3.95,4.15,4.28,4.4,4.8,5.6,5.9,6.05] if V=='roi' else [])+([end+z for z in(.36,.5,.65,.8,1,1.3,2.4,3.3,3.9)] if gain else [5.6]);K=set(range(N)) if MODE=='film' else {IMP+int(z*30) for z in TT}
        d=f'{O}/{V}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d);cx,cy=[(z['x']+z['width']/2,z['y']+z['height']/2) for z in[pg.locator('#gV').bounding_box()]][0]
        for i in range(N):
            if i==20:pg.evaluate("document.querySelector('#gV').click()")
            if i==cl:pg.evaluate("(document.querySelector('#bOk')||document.querySelector('#erOk')).click()")
            if i==cl-14:z=pg.locator('#bOk,#erOk').first.bounding_box();X0,Y0=cx,cy;cx,cy=z['x']+z['width']/2,z['y']+z['height']/2
            if cl>0 and i>=cl-14:u=min(1,(i-cl+14)/11);vis=i<cl+8;x0,y0=W*.7,H*.95
            else:u=min(1,i/14);vis=i<30;x0,y0=W*.62,H*.6
            u=u*u*(3-2*u);pg.evaluate("([x,y,d,h])=>{__cur(x,y,d);document.getElementById('__c').style.display=h?'':'none';__step(1000/30)}",[x0+(cx-x0)*u,y0+(cy-y0)*u,int(17<=i<21 or cl-3<=i<cl+1),int(vis and not TEL)])
            if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
        json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(V,N,pg.evaluate('__log'),V0);c.close()
    b.close()
