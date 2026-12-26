import os,sys,json
R='/home/claude/nuzlol---arena';sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
os.environ['NZFONTS']='/tmp/f/package/files';os.environ['NZSHOTS']='/tmp/t/out'
exec(open(__file__).read().split("if __name__")[0]);os.makedirs('/tmp/t/e',exist_ok=True)
K=json.load(open(R+'/skins.json'));I=lambda c,t:next(x[0] for x in K[c] if t in x[1].replace('\xa0',' '))
Q={'yasuo':dict(c='Yasuo',av=0,ap=I('Yasuo',"Ouest"),el='feu',k='nor',p=3),
'long':dict(c='AurelionSol',av=0,ap=I('AurelionSol','architecte divin'),el='etoiles',k='leg',p=7),
'debut':dict(c='Jhin',av=0,ap=I('Jhin','SKT'),el='victoire',k='nor',p=5),
'instable':dict(c='Yasuo',av=0,ap=I('Yasuo','Ouest'),el='feu',k='ins',x='s',p=3),
'instable-b':dict(c='Jinx',av=0,ap=K['Jinx'][3][0],el='farce',k='ins',x='b',p=5),
'leg':dict(c='Yasuo',av=I('Yasuo','Ouest'),ap=I('Yasuo','rêve') if any('rêve' in x[1] for x in K['Yasuo']) else 17,el='etoiles',k='leg',p=7),
'shy':dict(c='Ahri',av=0,ap=I('Ahri','K/DA Ahri'),el='etoiles',k='shy',p=5)}
D='/tmp/t/g';os.makedirs(D,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(w,h,ph,rm=True,evo=None,nick={}):
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block',reduced_motion='reduce' if rm else 'no-preference');srv.routes(c,ev=False,evo=True,ph=bool(ph))
        if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
        c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
        if evo:c.route('**/evo.js*',lambda q:q.fulfill(status=200,content_type='text/javascript',body=open(evo).read()))
        pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');r=run(9);noev(r);r['nick']=nick
        pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(700);return pg
    CK="(()=>{const ST=window.setTimeout;window.setTimeout=(f,d,...a)=>d>8000?0:ST(f,d,...a);const R=requestAnimationFrame.bind(window),N=performance.now.bind(performance);let q=[],v=0,t=0;window.requestAnimationFrame=f=>v?(q.push(f),0):R(w=>v?q.push(f):f(w));performance.now=()=>v?t:N();window.__go=()=>{t=N();v=1;document.getAnimations().forEach(a=>a.pause())};window.__st=d=>{t+=d;const z=q;q=[];z.forEach(f=>f(t));document.getAnimations().forEach(a=>{if(a.playState!=='paused')a.pause();a.currentTime=(a.currentTime||0)+d})}})()"
    for m,(w,h,ph) in {'pc':(1920,1080,0),'tel':(1280,577,1)}.items():
        for t,l in (('spi',"L.Aphelios.l"),('max',"L.Ahri.l.map((x,i)=>({...x,n:['Lignée des farceurs','Lignée des champions','Lignée de l’univers parallèle','Lignée WWWWWWWWWWWWWWWWWWWWWWW'][i]}))")):
            pg=page(w,h,ph,rm=True);pg.evaluate("s=>window.__E(s)","loadLin().then(L=>evTree('Ahri',"+l+"));0");pg.wait_for_selector('.li',timeout=20000);pg.wait_for_timeout(900)
            print(m,t,pg.evaluate("()=>[...document.querySelectorAll('.li')].map(e=>{const u=e.querySelector('u').getBoundingClientRect(),r=e.getBoundingClientRect();return [e.querySelector('u').textContent,Math.round(u.left-r.left),Math.round(r.right-u.right),e.querySelector('u').style.fontSize,e.querySelector('u').className]})"));pg.screenshot(path=f'{D}/{m}-nom-{t}.png');pg.context.close()
    import shutil;shutil.rmtree('/tmp/t/vid3',ignore_errors=True);os.makedirs('/tmp/t/vid3')
    c=b.new_context(viewport={'width':1280,'height':720},service_workers='block',reduced_motion='no-preference');srv.routes(c,ev=False,evo=True);c.add_init_script(CK);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda x:print('ERR',x));pg.goto('http://127.0.0.1:8765/index.html');r=run(9);noev(r)
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(600);pg.evaluate("__go()");pg.evaluate("s=>window.__E(s)",'evPlay('+json.dumps(Q['leg'])+');0');pg.wait_for_timeout(2500)
    for k in range(264):
        pg.evaluate("__st(1000/24)");pg.screenshot(path=f'/tmp/t/vid3/{k:04d}.jpg',type='jpeg',quality=92)
    b.close()
