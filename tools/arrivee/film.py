# maquette des arrivées d'évolution, filmées dans le vrai jeu (victoire de Mordekaiser, 3e victoire : évolution infernale). python3 film.py A|B|C [skin d'arrivée instable non montré] ; puis son.py et montage.py
import os,sys,re,base64,subprocess,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));MO=sys.argv[1];W,H=(1600,900);PORT={'A':8765,'B':8766,'C':8767}[MO]
os.environ['NZROOT']=R;O=os.environ.setdefault('NZSHOTS','/tmp/arr');os.makedirs(O,exist_ok=True);CH='Mordekaiser'
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1];sys.argv=[R+'/tools/film/essai.py'];exec(open(sys.argv[0]).read().replace('Jinx',CH).replace('srv.serve()',f'srv.serve({PORT})'))
import inspect;exec(inspect.getsource(srv.routes).replace('8765',str(PORT)),srv.__dict__)
M="if(S.run&&S.run.rez){delete S.run.rez;save()}";SRC=open(R+'/index.html').read();assert M in SRC;HTML=SRC.replace(M,M+'\nwindow.__E=s=>eval(s);')
# la porte (phrase + Continuer) s'ouvre juste avant le son et le départ de l'évolution
p0="    if(AC&&unlocked&&O.sfx&&AG.sfx&&fast===1){N.sons(AC,AG.sfx,ABUF);N.partition(sc)}";p1="    setTimeout(()=>{if(st.isConnected)fini()},(F+4)*1000/fast);";q0=" LG('evo:'+o.el+':'+o.k+(o.x?':'+o.x:''),0);";assert all(HTML.count(z)==1 for z in(p0,p1,q0))
HTML=HTML.replace(q0,'').replace(p0,'    const lance=()=>{'+q0+p0).replace(p1,p1+"};window.__porte&&!o.re?ARV.porte(st,o,lance):lance();")
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    r=run(8,bon={});r.pop('ev');r.update(active=CH,ar={'g':8,'c':CH});r['or']=5;r['pb'][CH]=2-sum(1 for l in r['log'] if l['c']==CH and l['r']=='V');r['lin']={CH:json.load(open(R+'/lignees.json'))[CH]['l'][1]}
    c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,evo=True,tr=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));U=f'http://127.0.0.1:{PORT}/index.html';pg.goto(U);pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200)
    pg.evaluate("s=>window.__E(s)",open(R+'/tools/arrivee/arr.js').read());pg.evaluate("m=>window.__E(`{const p0=passe;passe=(f,a)=>{const q=S.run.evq&&S.run.evq[0];return a&&q?ARV.joue('${m}',pUrl(q.c,skinOf(q.c)),f):p0(f,a)}}`)",MO)
    pg.evaluate("window.__porte="+str(int(MO=='C')));pg.mouse.click(5,5);pg.wait_for_timeout(300);pg.click('#cur');pg.wait_for_selector('.arn.p2 .st',timeout=9000);pg.wait_for_timeout(900);pg.click('.st[data-p="2"]');pg.wait_for_timeout(1500)
    pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);V0=pg.evaluate('__vtn()')
    d=f'{O}/{MO}';subprocess.run(['rm','-rf',d]);os.makedirs(d);deb=None;k=0;fin=None;i=0;G=Y=X=None
    while i<30*30:
        if i==3:pg.evaluate("document.querySelector('#gV').click()")
        # curseur : vers « Continuer » (victoire), puis vers « Continuer » (évolue)
        if i==138:z=pg.locator('#ovBody button:visible',has_text='Continuer').first;X=None
        if 150<=i<=180:
            if X is None:z=pg.locator('#ovBody button:visible',has_text='Continuer').first.bounding_box();X=(W*.62,H*.97,z['x']+z['width']/2,z['y']+z['height']/2)
            u=min(1,(i-150)/16);u=u*u*(3-2*u);pg.evaluate("z=>{__cur(...z);document.getElementById('__c').style.display=''}",[X[0]+(X[2]-X[0])*u,X[1]+(X[3]-X[1])*u,int(167<=i<171)])
        if i==181:pg.evaluate("document.getElementById('__c').style.display='none'")
        if i==168:pg.evaluate("[...document.querySelectorAll('#ovBody button')].filter(b=>b.offsetParent&&b.textContent.trim()==='Continuer')[0].click()")
        if MO=='C' and G is None and pg.evaluate("!!document.getElementById('arGo')"):G=i+100
        if G and G-24<=i<=G+12:
            if Y is None:z=pg.locator('#arGo').bounding_box();Y=(W*.66,H*.99,z['x']+z['width']/2,z['y']+z['height']/2)
            u=min(1,(i-G+24)/20);u=u*u*(3-2*u);pg.evaluate("z=>{__cur(...z);document.getElementById('__c').style.display=''}",[Y[0]+(Y[2]-Y[0])*u,Y[1]+(Y[3]-Y[1])*u,int(G-1<=i<G+4)])
            if i==G:pg.evaluate("document.getElementById('arGo').click()")
            if i==G+12:pg.evaluate("document.getElementById('__c').style.display='none'")
        pg.evaluate("__step(1000/30)");i+=1
        if i%15==0:
            L=pg.evaluate('__log');a=[z for z in L if z[0]=='arr-'+MO]
            if fin is None and pg.query_selector('#evGo'):fin=i+50
        if i>=135:# la fin de la victoire, puis tout
            open(f'{d}/{k:04}.jpg','wb').write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']));k+=1
        if pg.evaluate("VOYx=>!!document.getElementById('voy')||!!document.querySelector('.ecv')",0):pg.wait_for_timeout(15)
        if fin and i>=fin:break
    L=pg.evaluate('__log');json.dump([k,L,V0+135*1000/30],open(d+'.json','w'));print(MO,k,[(n,round((t-V0)/1000-4.5,2)) for n,t in L]);b.close()
