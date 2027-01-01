# filme le sommet dans le vrai jeu, horloge pilotée. python3 film.py film|vues [tel] ; NZN = taille de la cordée ; montage : tools/victoire/montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));_A=sys.argv[:];MODE=sys.argv[1];TEL='tel' in sys.argv;W,H=(1280,577) if TEL else (1600,900)
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/sommet');os.makedirs(O,exist_ok=True)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read())
SRC=open(R+'/index.html').read();M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,ph=TEL,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    if TEL:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');n=int(os.environ.get('NZN','5'));r=run(50);r.pop('ev')
    E=(T+['Lux','Ahri','Thresh']);D=['Lux','Ahri','Thresh'];r['team']=T[:n];r['dead']=[{'c':x,'t':'x'} for x in D];r['skin'].update({'Lux':7,'Ahri':3,'Leona':4,'Jinx':13,'Brand':4});r['camps']=[10,20,30,40]
    for l in r['log']:
        h=l['h']
        if l['r']=='V':
            l['c']=E[(h*h+h//4)%(8 if h<34 else n)];l['sk']=r['skin'].get(l['c'],0) if h>24 else 0
            if h%4==1 and h>4 or h==50:l['r']='V'
            if h in(7,13,18,24,29,35,38,42,46,49):l['r']='D'
            elif h%6==2:l['top']=1
    r['log'].insert(0,{'c':'Garen','r':'V','t':'x','h':50,'sk':22});r['losses']=sum(l['r']=='D' for l in r['log']);r['wins']=50-r['losses'];r['pb']={}
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);print('rechargement au sommet :',pg.evaluate("!!document.querySelector('.smt')"));pg.evaluate("window.__E(`$('ov').hidden=true;$('ovBody').className='';$('ovBody').innerHTML='';VOY.on=0;render(true)`)");pg.mouse.click(5,5);pg.evaluate("document.fonts.load('700 28px Cinzel')");pg.wait_for_timeout(300)
    pg.evaluate("window.__vt0(performance.now());window.__on=1");cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()');pg.evaluate("window.__log.length=0")
    pg.wait_for_timeout(2500);FIN=float(os.environ.get('NZT','17.5'));N=int(FIN*30);K=set(range(N)) if MODE=='film' else {int(float(z)*30) for z in os.environ.get('NZV','0.5,2.5,4,5.5,6.6,7.6,9,10.2,11,14').split(',')};d=f'{O}/sommet{n}{"-tel" if TEL else ""}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
    for i in range(N):
        pg.evaluate("__step(1000/30)")
        if i==10:pg.evaluate("window.__E('afterGame()')")
        if 24<i<80 and pg.evaluate("document.getElementById('ovBody').dataset.att||''"):pg.wait_for_timeout(150)
        if i==N-60 and MODE=='film':pg.click('#chN')
        if i in K:open(f'{d}/{i:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']))
    json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(N,pg.evaluate('__log'),V0);b.close()
