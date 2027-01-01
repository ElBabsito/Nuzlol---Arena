# Titres sur deux lignes (26/12) : nom ou surnom entre deux filets d'or, phrase dessous (NZFONTS, NZSHOTS ; ONLY='arene capture' pour un seul écran)
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
exec(open(__file__).read().split("if __name__")[0])
os.makedirs(OUT+'/titres',exist_ok=True)
NK={'Jinx':'Reine des Fusées','Brand':'WWWWWWWWWWWWWWWW','Leona':'Soleil'}
n0=lambda **k:lambda r:(noev(r),r.update(nick=NK,**k))
ar=lambda c:n0(bon={},active=c,ar={'g':8,'c':c})
Z=[('arene-long',8,ar('Jinx'),'gameMenu()'),('arene-court',8,ar('Garen'),'gameMenu()'),('arene-pire',8,ar('Brand'),'gameMenu()'),
('depart',12,n0(gone=['Jinx']),'goneMsg()'),('depart-pire',12,n0(gone=['Brand']),'goneMsg()'),
('recon',12,n0(bon={'recon':1},idle={'Leona':8,'Jinx':9}),"openSac('recon');setTimeout(()=>document.querySelector('#ovBody .pk').click(),300)"),
('capture',9,n0(team=T[:4],caps=2,offer=['AurelionSol','Lux','Zed'],shiny={}),"modal('Capture réussie','AurelionSol',[nm('AurelionSol'),'rejoint ta cordée'],'',[{t:'Continuer',cls:'big'}])"),('capture-pleine',9,n0(offer=['AurelionSol','Lux','Zed'],caps=2),"modal('Capture réussie','AurelionSol',[nm('AurelionSol'),'t\\'attend au camp de base'],'Ta cordée est complète.',[{t:'Continuer',cls:'big'}])"),
('fiche-game',9,n0(),'gameInfo(8)'),('shiny-build',9,n0(),"shinyBuild('AurelionSol',()=>{})"),('shiny-skin',9,n0(),"shinySkin('AurelionSol',()=>{})"),
('bandeau',9,n0(),"shyNote('AurelionSol',false)"),('bandeau-camp',9,n0(),"shyNote('AurelionSol',true)")]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m,(w,h,ph) in {'pc':(1920,1080,0),'pcm':(1440,900,0),'pcs':(1280,720,0),'tel':(1280,577,1)}.items():
        for t,g,f,js in Z:
            if os.environ.get('ONLY') and not any(t.startswith(o) for o in os.environ['ONLY'].split()): continue
            c=b.new_context(viewport={'width':w,'height':h},service_workers='block');srv.routes(c,ev=False,ph=bool(ph))
            if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
            if t.startswith('depart'):c.add_init_script('window.__nzArFast=1')# le petit message (mouvements réduits) ; la scène : t_depart
            c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',t,e))
            pg.goto('http://127.0.0.1:8765/index.html');r=run(g);f(r)
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(700);pg.evaluate("s=>window.__E(s)",js);pg.wait_for_timeout(900)
            if t.startswith('arene') : pg.click('[data-p="1"]');pg.wait_for_timeout(700)
            o=pg.evaluate("()=>[...document.querySelectorAll('.tn>span,.tp,.shynote strong,.shynote em,.sth .pntx,.box button,.letter')].filter(e=>e.getClientRects().length).map(e=>{const r=e.getBoundingClientRect(),q=e.closest('.box,.shynote,.sth,.bscr,#ovBody').getBoundingClientRect();return [r.left<q.left-1||r.right>q.right+1||r.top<-1||r.bottom>innerHeight+1||e.scrollWidth>e.clientWidth+1&&e.tagName!='SPAN',e.className||e.tagName,e.textContent.slice(0,24),Math.round(r.top),Math.round(r.bottom)]})")
            z=pg.evaluate("()=>{const n=document.querySelector('#ovBody .tn'),p=document.querySelector('#ovBody .tp');if(!n)return null;const a=n.firstElementChild,A=a.getBoundingClientRect(),P=(()=>{const g=document.createRange();g.selectNodeContents(p);return g.getBoundingClientRect()})(),N=n.getBoundingClientRect(),F=[...['::before','::after']].map(x=>parseFloat(getComputedStyle(n,x).width));const g=document.createRange();g.selectNodeContents(a);const G=g.getBoundingClientRect();return {F,dx:Math.abs((A.left+A.right)/2-(P.left+P.right)/2),dessous:P.top>=A.bottom-8,plein:G.width<=A.width+1,taille:parseFloat(getComputedStyle(a).fontSize)>parseFloat(getComputedStyle(p).fontSize)}}")
            bon=not any(x[0] for x in o) and bool(o) and (t.startswith('bandeau') or z and z['dx']<2 and z['dessous'] and z['plein'] and z['taille'] and min(z['F'])>8 and abs(z['F'][0]-z['F'][1])<1)
            print('OK ' if bon else 'ECHEC',m,t,'' if bon else (z,o));pg.screenshot(path=f'{OUT}/titres/{m}-{t}.png');c.close()
    b.close()
