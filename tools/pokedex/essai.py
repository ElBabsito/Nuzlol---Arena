# Maquette du livre des lignées (pas dans le jeu) : captures. NZFONTS ; python3 essai.py sortie
import sys,os,json,random
O=sys.argv[1];D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(D));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
exec(open(__file__).read().split("if __name__")[0])
LI=json.load(open(R+'/lignees.json'));rd=random.Random(8);DEX={}
def fait(c,k=99):  # fausses données : chaque lignée avancée au hasard
    g=[]
    for z in LI[c]['l']:
        n=3 if k==99 else rd.choice([0,0,1,1,2,3])
        for i,s in enumerate(z['s'][:n]):
            if s>=0:
                if s not in g:g.append(s)
                if k==99 and z.get('b') and z['b'][0]==i:g.append(z['b'][1])
    return g
for c in LI:
    if rd.random()<.42:DEX[c]=dict(v=rd.randint(1,19),t=rd.randint(0,5),g=fait(c,1),i=[])
for c in('Azir','Briar','Gwen','Diana'):
    if c in LI:DEX[c]=dict(v=24,t=6,g=fait(c),i=[])
a=LI['Ahri']['l'];DEX['Ahri']=dict(v=17,t=4,g=[a[0]['s'][0],a[2]['s'][0],a[1]['s'][0],a[1]['s'][1],a[1]['s'][2],a[3]['s'][0]],i=[[a[3]['s'][0],'s',0,'feu'],[a[0]['s'][1],'b',a[0]['s'][0],'etoiles']])
for c in('Brand','Blitzcrank','Alistar','Aatrox'):
    if c in DEX and LI[c]['l'][0]['s'][1]>=0:DEX[c]['i']=[[LI[c]['l'][0]['s'][1],'d',LI[c]['l'][0]['s'][0],LI[c]['l'][0]['e'][1]]]
k=HTML.rindex('</style>');HTML=HTML[:k]+open(D+'/livre.css').read()+HTML[k:]
k=HTML.index("/* Équipe (PC) : l'image instable");HTML=HTML[:k]+'window.__DEX='+json.dumps(DEX)+';\n'+open(D+'/livre.js').read()+HTML[k:]
_h='<button class="svl" id="impHome">';HTML=HTML.replace(_h,'<button class="ghost panb" id="dexHome">Livre des lignées</button>'+_h,1)
_j='>Panthéon (${panN()})</button></div>';assert _j in HTML;HTML=HTML.replace(_j,_j[:-6]+'<button id="dexJ">Lignées</button></div>',1)
_o="el=>{bind(el);";assert _o in HTML;HTML=HTML.replace(_o,_o+"el.querySelector('#dexJ').onclick=()=>dexOpen(null);",1)
def ouvre(b,w,h,ph,dpr=1,**k):
    c=b.new_context(viewport={'width':w,'height':h},service_workers='block',device_scale_factor=dpr,**k);srv.routes(c,ev=False,evo=True,ph=bool(ph))
    if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
    c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('response',lambda r:r.status>=400 and print(r.status,r.url));g.goto('http://127.0.0.1:8765/index.html')
    r=run(9);noev(r);g.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);g.reload();g.wait_for_timeout(700);return g
if os.environ.get('SEUL')!='0':
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m,(w,h,ph) in {'pc':(1920,1080,0),'pcs':(1280,720,0),'tel':(1280,577,1)}.items():
        g=ouvre(b,w,h,ph,2 if m!='pc' else 1);g.evaluate('dexOpen()');g.wait_for_timeout(1500);g.screenshot(path=f'{O}/{m}-1.png')
        for c in('Ahri','Azir','Zed','Blitzcrank'):
            g.evaluate('c=>dexOpen(c)',c);g.wait_for_timeout(1500);g.screenshot(path=f'{O}/{m}-{c}.png')
        g.context.close()
    b.close()
