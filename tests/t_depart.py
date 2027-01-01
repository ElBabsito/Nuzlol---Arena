# Départ d'un champion délaissé (31/12) : il redescend le sentier avec sa lanterne, sa lettre se déplie (NZFONTS, NZSHOTS)
import os,sys,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ['NZROOT']=R;sys.argv=[R+'/tools/film/essai.py']
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read());L=json.load(open(R+'/lettres.json'));N=[0,0];E=[]
HT=open(R+'/index.html').read().replace("if(S.run&&S.run.rez){delete S.run.rez;save()}","if(S.run&&S.run.rez){delete S.run.rez;save()}\nwindow.__E=s=>eval(s);")
def ok(n,x):N[0]+=1;N[1]+=bool(x);x or print('ECHEC',n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required'])
    def mk(w,h,ph=0,g=12,gone=('Brand',),sans=0,**k):
        c=b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k);srv.routes(c,ev=False);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HT));c.add_init_script('window.__nzSnd=[]')
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        if sans:c.route('**/lettres.json*',lambda q:q.fulfill(status=404,body=''))
        pg=c.new_page();pg.on('pageerror',lambda e:E.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html');r=run(g);r.pop('ev',None);r['team']=[x for x in r['team'] if x not in gone]
        pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,5);pg.wait_for_timeout(1500);pg.evaluate("g=>{window.__g=g;window.__E('S.run.gone=window.__g;save()')}",list(gone));return c,pg
    get=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    ouvre=lambda pg:(pg.wait_for_timeout(300),pg.locator('.dpt').count() or pg.evaluate("window.__E('goneMsg()')"),pg.wait_for_selector('.dpt canvas',timeout=9000),pg.wait_for_function("window.__nzSnd.some(x=>x[0]==='depart')||1"))
    ferme=lambda pg:pg.wait_for_function("document.getElementById('ov').hidden",timeout=20000)
    for w,h,ph,g in ((1280,720,0,12),(1920,1080,0,36),(2560,1080,0,12),(1280,577,1,36)):
        t=f'{w}x{h} : ';c,pg=mk(w,h,ph,g);ouvre(pg);ok(t+'décor',('neige' if g>30 else 'terre') in pg.evaluate("document.querySelector('.dpt .rcS').style.backgroundImage"));ok(t+'pas de lettre trop tôt',pg.locator('#dpOk').count()==0)
        pg.wait_for_selector('#dpOk',timeout=60000);pg.wait_for_timeout(3500);pg.screenshot(path=f'{OUT}/depart-{w}x{h}.png')
        ok(t+'son',pg.evaluate("__nzSnd.map(x=>x[0]).filter(x=>/^(depart|lettre)$/.test(x)).join()")=='depart,lettre')
        v=pg.evaluate("""L=>{const e=document.querySelector('.dpl'),o=[],B=document.querySelector('#dpOk').getBoundingClientRect(),H=document.querySelector('.dph').getBoundingClientRect(),y=e.getBoundingClientRect();if(H.top<4||H.bottom>y.top+1||B.top<y.bottom-1||B.bottom>innerHeight-4||y.left<0)o.push('cadre');
          for(const k in L){e.querySelectorAll(':scope>p,:scope>small').forEach(n=>n.remove());e.insertAdjacentHTML('beforeend',window.__E('dpTxt')(L[k],k));window.__E('dpFit')(e,L[k]);const P=[...e.querySelectorAll(':scope>p')],h=e.offsetHeight,z=P[P.length-1],s=e.querySelector(':scope>small');
            if(P[0].offsetTop<h*.08||z.offsetTop+z.offsetHeight>h*.76||s.offsetTop<z.offsetTop+z.offsetHeight||[...e.querySelectorAll(':scope>p span')].some(n=>{const a=n.getBoundingClientRect(),b=e.getBoundingClientRect();return a.left<b.left+b.width*.08||a.right>b.right-b.width*.08}))o.push(k)}return o}""",L)
        ok(t+'173 lettres dans la feuille '+str(v[:6]),not v);pg.click('#dpOk');ferme(pg);ok(t+'fermé, plus rien en attente','gone' not in get(pg));c.close()
    # clic pour passer ; deux départs d'affilée ; rechargement en pleine scène
    c,pg=mk(1440,900,gone=('Brand','Jinx'));ouvre(pg);pg.wait_for_timeout(2500);pg.mouse.click(300,300);pg.wait_for_selector('#dpOk',timeout=5000);ok('clic = la lettre','Brand' in pg.inner_text('.dph').title());pg.mouse.click(300,300);pg.wait_for_timeout(200);ok('un seul bouton',pg.locator('#dpOk').count()==1)
    pg.keyboard.press('Escape');pg.wait_for_timeout(300);ok('Échap ne ferme pas',pg.locator('#dpOk').is_visible());pg.wait_for_timeout(2500);pg.click('#dpOk');pg.wait_for_function("!document.querySelector('#dpOk')&&document.querySelector('.dpt canvas')",timeout=20000);ok('le 2e suit',get(pg)['gone']==['Jinx'])
    pg.reload();pg.wait_for_timeout(2500);ok('rechargement : gardé',get(pg)['gone']==['Jinx']);ouvre(pg);pg.wait_for_timeout(2500);pg.mouse.click(300,300);pg.wait_for_selector('#dpOk');ok('sa lettre à lui','trois explosions' in pg.inner_text('.dpl'));pg.wait_for_timeout(3000);pg.keyboard.press('Enter');ferme(pg);ok('Entrée = continuer','gone' not in get(pg));c.close()
    for w,h,ph in ((1280,720,0),(1280,577,1)):
        c,pg=mk(w,h,ph);pg.evaluate("window.__E('S.run.nick={Brand:`WWWWWWWWWWWWWWWW`}')");ouvre(pg);pg.wait_for_timeout(2500);pg.mouse.click(300,300);pg.wait_for_selector('#dpOk',timeout=5000);pg.wait_for_timeout(3500);pg.screenshot(path=f'{OUT}/depart-surnom-{w}x{h}.png')
        z=pg.evaluate("()=>{const G=document.createRange();G.selectNodeContents(document.querySelector('.dph h2 span'));const t=G.getBoundingClientRect(),d=document.querySelector('.dph').getBoundingClientRect(),l=document.querySelector('.dpl').getBoundingClientRect(),g=document.createRange();g.selectNodeContents(document.querySelector('.dpl>small'));const s=g.getBoundingClientRect();return[t.width/d.width,(s.left-l.left)/l.width,(s.right-l.left)/l.width,Math.abs(t.left+t.right-innerWidth)/2]}");ok(f'{w}x{h} surnom de 16 W {z}',z[0]<=.9 and z[1]>.22 and z[2]<.8 and z[3]<4);c.close()
    c,pg=mk(1440,900,sans=1);ouvre(pg);pg.wait_for_timeout(2500);pg.mouse.click(300,300);pg.wait_for_selector('#dpOk',timeout=5000);ok('lettres.json manquant : une phrase quand même',len(pg.locator('.dpl>p').first.inner_text())>8);c.close()
    c,pg=mk(1440,900,reduced_motion='reduce');pg.wait_for_timeout(500);pg.locator('#ov:not([hidden])').count() or pg.evaluate("window.__E('goneMsg()')");pg.wait_for_timeout(800);ok('mouvements réduits : message simple',pg.locator('.dpt').count()==0 and 'quitté' in pg.inner_text('#ovBody').lower());c.close()
    b.close()
S=open(R+'/sw.js').read();ok('hors connexion',all(x in S for x in("'depart','lettre'","'lettres.json'","'img/renc/depart-'")) and all(os.path.exists(f'{R}/img/renc/depart-{n}.webp') for n in 'terre neige lanterne crochet lettre feuille'.split()));ok('erreurs JS '+str(E[:2]),not E)
print(f't_depart : {N[1]}/{N[0]}');sys.exit(N[0]!=N[1])
