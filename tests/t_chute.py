# La chute (01/01/2027) : la cordée pend à trois cordes qui lâchent l'une après l'autre, puis bilan (NZFONTS, NZSHOTS)
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ['NZROOT']=R;sys.argv=[R+'/tools/film/essai.py']
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
exec(open(sys.argv[0]).read());N=[0,0];E=[];D7=['Garen','Yasuo','Leona','Jinx','Brand','Lux','Ahri','Ashe','Zed']
HT=open(R+'/index.html').read().replace("if(S.run&&S.run.rez){delete S.run.rez;save()}","if(S.run&&S.run.rez){delete S.run.rez;save()}\nwindow.__E=s=>eval(s);")
def ok(n,x):N[0]+=1;N[1]+=bool(x);x or print('ECHEC',n)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def mk(w,h,n,g=17,ph=0,sans='',add=None,**k):
        c=b.new_context(viewport=dict(width=w,height=h),service_workers='block',**k);srv.routes(c,ev=False);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HT))
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        if sans:c.route(sans,lambda q:q.fulfill(status=404,body=''))
        pg=c.new_page();pg.on('pageerror',lambda e:E.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html');r=run(g);r.pop('ev',None);r['losses']=n;r['wins']=g-n;r['team']=[];r['dead']=[{'c':x,'t':'x'} for x in reversed(D7[:n])];r.update(add or {})
        pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1200);return c,pg
    lance=lambda pg:(pg.wait_for_function("(()=>{const c=document.querySelector('.cht canvas');return c&&c.width>1000})()",timeout=15000))
    cadre="""()=>{const o=[],W=innerWidth,H=innerHeight,e=[...document.querySelectorAll('.cht .dph h2 span,.cht .dph p,.chb,.cht .arR button')].map(n=>n.getBoundingClientRect());e.forEach((r,i)=>{if(r.left<4||r.right>W-4||r.top<4||r.bottom>H-4)o.push('bord'+i);if(i&&i<4&&r.top<e[i-1].bottom-2&&i!==0)o.push('touche'+i)});const[a,b]=e.slice(-2);if(Math.abs(a.width-b.width)>1||a.right>b.left)o.push('boutons');document.querySelectorAll('.chs span,.chp b').forEach(n=>{if(n.scrollWidth>n.clientWidth+1)o.push('texte')});return o}"""
    for w,h,ph,g,n in ((1280,720,0,17,5),(1920,1080,0,36,7),(2560,1080,0,17,2),(1280,577,1,36,5),(1440,900,0,3,1),(1440,900,0,40,9)):
        t=f'{w}x{h} n={n} : ';c,pg=mk(w,h,n,g,ph);lance(pg);ok(t+'pas de bilan trop tôt',pg.locator('#chN').count()==0);pg.wait_for_selector('#chN',timeout=60000);pg.wait_for_timeout(1400);pg.screenshot(path=f'{OUT}/chute-{w}x{h}-{n}.png')
        v=pg.evaluate(cadre);ok(t+'bilan dans le cadre '+str(v),not v);ok(t+'game',f'game {g}' in pg.inner_text('.dph').lower());ok(t+'Nouvelle run à gauche',pg.locator('.cht .arR button').all_inner_texts()[0].lower()=='nouvelle run');ok(t+'une seule fois au Panthéon',pg.evaluate("window.__E('PN.runs.length')")==1);c.close()
    # clic pour passer, un seul bilan, Échap ne ferme pas, boutons
    for bt in('chN','chP'):
        c,pg=mk(1440,900,5);lance(pg);pg.wait_for_timeout(2500);pg.mouse.click(300,500);pg.wait_for_selector('#chN',timeout=6000);pg.mouse.click(300,500);pg.wait_for_timeout(900);ok('un seul bilan',pg.locator('#chN').count()==1);pg.keyboard.press('Escape');pg.wait_for_timeout(300);ok('Échap ne ferme pas',pg.locator('#chN').is_visible())
        pg.click('#'+bt);pg.wait_for_timeout(1500);ok(bt+' : run rangée',pg.evaluate("window.__E('S.run')") is None);ok(bt,pg.evaluate("document.getElementById('ov').hidden") and pg.is_visible('#start') if bt=='chN' else 'chute' in pg.inner_text('.rfh').lower());c.close()
    # rechargement en pleine scène : la run est déjà au Panthéon, une seule fois
    c,pg=mk(1440,900,5);lance(pg);pg.wait_for_timeout(800);pg.reload();pg.wait_for_selector('.cht canvas',timeout=15000);pg.wait_for_selector('#chN',timeout=60000);ok('rechargement : gardée une fois',pg.evaluate("window.__E('PN.runs.length')")==1);pg.screenshot(path=f'{OUT}/chute-recharge.png');pg.click('#chN');pg.wait_for_timeout(1500);ok('rechargement : on peut repartir',pg.is_visible('#start'));c.close()
    # surnom long, shiny, aucune victoire, images manquantes, mouvements réduits
    c,pg=mk(1280,577,3,17,1,add={'nick':{x:'WWWWWWWWWWWWWWWW' for x in D7},'shiny':{'Garen':1}});lance(pg);pg.wait_for_selector('#chN',timeout=60000);pg.wait_for_timeout(1400);v=pg.evaluate(cadre);ok('surnom long '+str(v),not v);pg.screenshot(path=f'{OUT}/chute-surnom.png');c.close()
    c,pg=mk(1280,720,2,2,add={'log':[{'c':'Yasuo','r':'D','t':'x','h':2,'sk':0},{'c':'Garen','r':'D','t':'x','h':1,'sk':0}],'caps':0,'camps':[]});lance(pg);pg.wait_for_selector('#chN',timeout=60000);ok('aucune victoire : pas de pilier',pg.locator('.chp').count()==0);c.close()
    c,pg=mk(1280,720,5,sans='**/img/renc/chute-*');lance(pg);pg.wait_for_selector('#chN',timeout=60000);ok('images manquantes : bilan quand même',True);c.close()
    c,pg=mk(1440,900,5,reduced_motion='reduce');pg.evaluate("window.__E(\"delete S.run.archived;postCapture()\")");pg.wait_for_timeout(900);ok('mouvements réduits : message simple',pg.locator('.cht').count()==0 and 'Run terminé' in pg.inner_text('#ovBody'));c.close();b.close()
S=open(R+'/sw.js').read();ok('hors connexion',"'img/renc/chute-'" in S and all(os.path.exists(f'{R}/img/renc/chute-{n}.webp') for n in 'terre terre-devant neige neige-devant corde bout noeud mousqueton'.split()));ok('erreurs JS '+str(E[:2]),not E)
print(E[:3]) if E else None;print(f't_chute : {N[1]}/{N[0]}');sys.exit(N[0]!=N[1])
