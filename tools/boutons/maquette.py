import os,sys
R='/home/claude/nuzlol---arena'
os.environ['NZFONTS']='/home/claude/f/node_modules/@fontsource/cinzel/files';os.environ['NZROOT']=R;os.environ['NZSHOTS']='/tmp/btn';os.makedirs('/tmp/btn',exist_ok=True)
want_=sys.argv[1:]
__file__=R+'/tools/captures/inventaire.py';sys.argv=['x'];exec(open(__file__).read().split("if __name__")[0])
# taille et place : au texte près, centrés, même largeur ; commun aux 3 styles
BASE="""
.arn .arR,.arn .rcB2 .arR,.arn .adb,.rcA{display:grid!important;grid-auto-flow:column;grid-template-columns:none!important;grid-auto-columns:1fr;width:max-content;gap:calc(26*var(--b))!important;margin-left:auto!important;margin-right:auto!important}
.arn .rcB2 .arR,.arn .adb{left:0!important;right:0!important}
.arn .arR button,.rcA button{position:relative;isolation:isolate;height:calc(52*var(--b))!important;min-height:0;padding:0 calc(38*var(--b))!important;font:700 calc(23*var(--b))/1 Cinzel,serif!important;letter-spacing:.02em;white-space:nowrap;border:0!important;border-radius:0!important;box-shadow:none!important;background:var(--bd)!important;color:var(--tx)!important;--c:calc(13*var(--b));clip-path:polygon(var(--c) 0,calc(100% - var(--c)) 0,100% var(--c),100% calc(100% - var(--c)),calc(100% - var(--c)) 100%,var(--c) 100%,0 calc(100% - var(--c)),0 var(--c));filter:none!important}
.arn .arR button::before,.rcA button::before{content:"";position:absolute;z-index:-1;inset:max(1px,calc(2*var(--b)));background:var(--bg);clip-path:inherit}
.arn .arR button::after,.rcA button::after{content:"";position:absolute;z-index:-1;inset:calc(6*var(--b));border:max(1px,calc(1*var(--b))) solid var(--li);clip-path:none;border-radius:calc(4*var(--b))}
.arn .arR,.rcA{filter:drop-shadow(0 calc(4*var(--b)) calc(9*var(--b)) rgba(0,0,0,.75))}
html.ph .arn .arR button,html.ph .rcA button{font-size:calc(26*var(--b))!important;height:calc(58*var(--b))!important}
"""
P=".arn .arR button,.rcA button";G=".arn .arR .ghost2,.rcA .ghost"
ST={'A':P+"{--bd:linear-gradient(135deg,#8A6D2B,#F3E2AE 50%,#8A6D2B);--bg:linear-gradient(180deg,#22304F,#111A2E);--li:rgba(230,203,134,.28);--tx:#F6E3AE}"+G+"{--bd:linear-gradient(135deg,#4A4736,#8D8262 50%,#4A4736);--bg:linear-gradient(180deg,#141C2E,#0B1120);--li:transparent;--tx:#BDB59F}",
'B':P+"{--bd:linear-gradient(135deg,#5E3F17,#E2B968 50%,#5E3F17);--bg:linear-gradient(180deg,#8A5E2A,#54340F);--li:rgba(255,224,160,.25);--tx:#FFEFC9;text-shadow:0 2px 3px rgba(30,12,0,.8)}"+G+"{--bd:linear-gradient(135deg,#3A2A18,#8A6B42 50%,#3A2A18);--bg:linear-gradient(180deg,#33261A,#1E150D);--li:transparent;--tx:#CDB998}",
'C':P+"{--bd:linear-gradient(180deg,#A79B86,#4A4238);--bg:linear-gradient(180deg,#6B6153,#443C33);--li:rgba(20,14,8,.45);--tx:#F7E6B8;text-shadow:0 -1px 0 #1a130a,0 2px 3px #000}"+G+"{--bd:linear-gradient(180deg,#6E665A,#2C2721);--bg:linear-gradient(180deg,#3B3630,#26221D);--li:transparent;--tx:#C2B9A6}"}
nb=lambda r:(noev(r),r.update(bon={},active='Jinx',ar={'g':9,'c':'Jinx'}))
SC={'defaite':(9,nb,"gameMenu();setTimeout(()=>{document.querySelector('.st[data-p=\"5\"]').click();setTimeout(()=>document.querySelector('#gV').click(),500)},300)",'D'),
'arene':(9,nb,"gameMenu();setTimeout(()=>document.querySelector('.st[data-p=\"2\"]').click(),400)",None),
'pacte':(8,ev({'k':'pact','st':0,'o':[{'k':'bouclier','p':'epuis','c':'Yasuo'},{'k':'relance','p':'fatigue'},{'k':'etendard','p':'dette'}]}),'openPact()',None)}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for ph in (0,1):
        for k,(g,f,js,m) in SC.items():
            if ph and k!='arene':continue
            c=b.new_context(viewport={'width':1280,'height':577} if ph else {'width':1600,'height':900},service_workers='block');srv.routes(c,ev=True,evo=True,ph=bool(ph))
            if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
            c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print(k,'JS',e));pg.goto('http://127.0.0.1:8765/index.html');r=run(g);f(r)
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(900);pg.evaluate("s=>{window.__E(s)}",js);pg.wait_for_timeout(2500)
            if m:pg.wait_for_selector('.arn.f-d',timeout=20000);pg.wait_for_timeout(700);pg.mouse.click(200,200);pg.wait_for_selector('#adOk',timeout=20000);pg.wait_for_timeout(1500);pg.evaluate("document.activeElement.blur()")
            elif k=='pacte':
                o=pg.locator('.rco').first
                if o.count():o.click();pg.wait_for_timeout(500)
            pg.mouse.move(5,5);n=f'/tmp/btn/{"tel" if ph else "pc"}-{k}';pg.screenshot(path=n+'-0.png')
            for s,css in ST.items():
                pg.evaluate("s=>{let e=document.getElementById('ZZ');if(!e){e=document.createElement('style');e.id='ZZ';document.body.appendChild(e)}e.textContent=s}",BASE+css);pg.wait_for_timeout(350);pg.screenshot(path=f'{n}-{s}.png')
                print(ph,k,s,pg.evaluate("()=>[...document.querySelectorAll('.arR button,.rcA button')].filter(e=>e.offsetParent&&e.getBoundingClientRect().width).map(e=>{const r=e.getBoundingClientRect();return [e.textContent,Math.round(r.left),Math.round(r.width),Math.round(r.height)]})"))
            c.close()
    b.close()
