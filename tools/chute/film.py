# filme la chute dans le vrai jeu, horloge pilotée. python3 film.py film|vues [tel] [neige] ; NZN = nombre de champions tombés ; montage : tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE=sys.argv[1];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/chute');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');NE='neige' in _A;n=int(os.environ.get('NZN','5'));G=36 if NE else 17;r=run(G);r.pop('ev')
    D=(T+['Lux','Ahri'])[:n];r['team']=[];r['dead']=[{'c':x,'t':'x'} for x in reversed(D)];r['skin'].update({'Lux':7,'Ahri':3});r['losses']=n;r['wins']=G-n;r['caps']=3;r['camps']=[10,20,30] if NE else [10];r['log'][4]['top']=1;r['log'][7]['top']=1
    L=[l for l in r['log'] if l['r']=='V']
    for i,x in enumerate(D):l=L[max(0,(n-1-i)*2)];l['r']='D';l['c']=x
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,5);pg.evaluate("document.fonts.load('700 28px Cinzel')");pg.wait_for_timeout(300)
    pg.evaluate("window.__E('laChute()')");pg.wait_for_function("(()=>{const c=document.querySelector('.cht canvas');return c&&c.width>1000})()");pg.wait_for_timeout(50)
    pg.wait_for_function("window.__E('document.querySelector(`.cht`)!==null')");pg.evaluate("new Promise(k=>setTimeout(k,2500))") if 0 else None
    pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0")
    pg.wait_for_timeout(2500);FIN=float(os.environ.get('NZT','13.5'));N=int(FIN*30);K=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','1.2,2.6,4.4,5.3,6.4,6.95,7.3,7.7,8.1,11').split(',')};d=f'{O}/chute{n}{"-neige" if NE else ""}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
