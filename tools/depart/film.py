# filme le départ d'un champion dans le vrai jeu, horloge pilotée. python3 film.py film|vues [tel] ; sorties dans $NZSHOTS, montage : tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE=sys.argv[1];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/depart');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');NE='neige' in _A;r=run(36 if NE else 12);r.pop('ev');QUI=os.environ.get('NZQUI','Brand');r['gone']=[QUI];r['team']=[c for c in T if c!=QUI]
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.evaluate("window.__E('ivReduced()')");pg.mouse.click(5,5)
    pg.evaluate("document.fonts.load('700 28px Cinzel')");pg.evaluate("Promise.all(['img/renc/depart-terre.webp','img/renc/depart-neige.webp'].map(u=>new Promise(k=>{const i=new Image;i.onload=k;i.src=u})))");pg.wait_for_timeout(300)
    pg.evaluate("window.__E('goneMsg()')");pg.wait_for_selector('.dpt canvas',timeout=8000);pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0;window.__log.push(['depart',__vtn()])")
    pg.wait_for_timeout(120);N=int((5.2+(6 if MODE=='film' else 4))*30);K=set(range(N)) if MODE=='film' else {int(z*30) for z in(.4,1.55,1.62,1.75,2.6,3.4,4.1,5.3,5.6,5.95,6.1,6.25,6.5,6.7,6.85,7,7.3,9)};d=f'{O}/depart{"" if QUI=="Brand" else "-"+QUI}{"-neige" if NE else ""}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
