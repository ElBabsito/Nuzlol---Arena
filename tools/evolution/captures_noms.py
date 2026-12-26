import os,sys,json
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]

exec(open(__file__).read().split("if __name__")[0]);os.makedirs('/tmp/evolution',exist_ok=True)
K=json.load(open(R+'/skins.json'));I=lambda c,t:next(x[0] for x in K[c] if t in x[1].replace('\xa0',' '))
Q={'yasuo':dict(c='Yasuo',av=0,ap=I('Yasuo',"Ouest"),el='feu',k='nor',p=3),
'long':dict(c='AurelionSol',av=0,ap=I('AurelionSol','architecte divin'),el='etoiles',k='leg',p=7),
'debut':dict(c='Jhin',av=0,ap=I('Jhin','SKT'),el='victoire',k='nor',p=5),
'instable':dict(c='Yasuo',av=0,ap=I('Yasuo','Ouest'),el='feu',k='ins',x='s',p=3),
'instable-b':dict(c='Jinx',av=0,ap=K['Jinx'][3][0],el='farce',k='ins',x='b',p=5),
'leg':dict(c='Yasuo',av=I('Yasuo','Ouest'),ap=I('Yasuo','rêve') if any('rêve' in x[1] for x in K['Yasuo']) else 17,el='etoiles',k='leg',p=7),
'shy':dict(c='Ahri',av=0,ap=I('Ahri','K/DA Ahri'),el='etoiles',k='shy',p=5)}
only=os.environ.get('ONLY','').split()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m,(w,h,ph) in {'pc':(1920,1080,0),'pcs':(1280,720,0),'tel':(1280,577,1)}.items():
        for t,o in Q.items():
          for nk in ((0,1) if t in('yasuo','instable-b') else (0,)):
            c=b.new_context(viewport={'width':w,'height':h},service_workers='block',reduced_motion='reduce');srv.routes(c,ev=False,evo=True,ph=bool(ph))
            if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
            c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',t,e))
            pg.goto('http://127.0.0.1:8765/index.html');r=run(9);noev(r)
            if nk:r['nick']={'Yasuo':'Le Vent du Désert','Jinx':'Reine des Fusées'}
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(700)
            pg.evaluate("s=>window.__E(s)",'evPlay('+json.dumps(o)+');0');pg.wait_for_selector('.efin',timeout=20000);pg.wait_for_timeout(1700)
            z=pg.evaluate("()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>{const g=document.createRange();g.selectNodeContents(e);const r=g.getBoundingClientRect();return [e.textContent.slice(0,40),...[r.left,r.top,r.right,r.bottom].map(Math.round)]});return q('.efin>*,.ecta')}")
            n=f'{m}-{t}{"-surnom" if nk else ""}';print(n,z);pg.screenshot(path=f'/tmp/evolution/{n}.png')
            if n=='pc-yasuo':
                a=pg.evaluate("s=>window.__E(s)","JSON.stringify(Object.entries(SK).map(([c,l])=>l.filter(x=>x[0]).map(x=>[nm(c),x[1],evCourt(c,x[0])])).flat())");open('/tmp/noms.json','w').write(a)
            c.close()
    b.close()
