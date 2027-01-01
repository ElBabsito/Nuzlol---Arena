# filme le marchand dans le vrai jeu, horloge pilotée. python3 film.py film|vues [tel] ; [neige] ; montage : tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE=sys.argv[1];TEL='tel' in _A;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/marchand');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');n=4;NE='neige' in _A;r=run(34 if NE else 13);r.pop('ev')
    r['or']=17
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);print('rechargement au sommet :',pg.evaluate("!!document.querySelector('.smt')"));pg.evaluate("window.__E(`$('ov').hidden=true;$('ovBody').className='';$('ovBody').innerHTML='';VOY.on=0;render(true)`)");pg.mouse.click(5,5);pg.evaluate("document.fonts.load('700 28px Cinzel')");pg.wait_for_timeout(300)
    pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0")
    FIN=float(os.environ.get('NZT','16'));N=int(FIN*30);K=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','3,4.5,6,7.5,8.2,9,10.5,12').split(',')};d=f'{O}/march{"-neige" if NE else ""}{"-tel" if TEL else ""}';subprocess.run(["rm","-rf",d]);os.makedirs(d)
    SH=['ent3','choc2','cad1','piment','filet1'] if NE else ['choc1','piment','filet1','cad2','ent3'];CL={4.2:'.mkO[data-i="2"]',6.2:'.mkO[data-i="1"]',7.6:'#mkA',10.4:'.mkO[data-i="4"]',11.6:'.mkO[data-i="3"]',12.8:'#mkA',15.3:'#mkP'} if MODE=='film' else {5:'.mkO[data-i="4"]',7:'.mkO[data-i="1"]',7.3:'#mkA'};CL={int(k*30):v for k,v in CL.items()}
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i==8:pg.evaluate("a=>window.__E(`passe(()=>openMarch({sh:${JSON.stringify(a[0])}},${a[1]},()=>{close();render()}),1)`)",[SH,NE])
        if 8<i<60:pg.wait_for_timeout(40)
        if i in CL:pg.click(CL[i],force=True,timeout=3000)
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
