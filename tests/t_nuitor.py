# Boutons « Nuit et or » (25/12) : sur chaque écran à boutons, texte jamais coupé, hauteur proche du texte, dans l'écran, deux boutons d'une rangée = même taille, rangée centrée, Annuler / Refuser à droite ; PC et téléphone (NZFONTS, NZSHOTS)
import os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ['NZROOT']=R
import socketserver;socketserver.BaseServer.handle_error=lambda *a:None
F_=__file__;__file__=R+'/tools/captures/inventaire.py';sys.argv=['x'];src=open(__file__).read();exec(src[:src.index("if __name__")])
S=[x for x in S if x[0][:2] in '01 06 07 08 09 10 11 12 13 14 15 16 20 22 23 24 25 26 27 28 29 30 33 40 41 42 43'.split()]
S+=[('61-valider',9,lambda r:(noev(r),r.update(bon={},active='Jinx',ar={'g':9,'c':'Jinx'})),"gameMenu();setTimeout(()=>document.querySelector('.st[data-p=\"2\"]').click(),300)"),
('62-surnom',9,noev,"openTeam();setTimeout(()=>document.querySelector('#fName').click(),300)"),('63-build',9,noev,"modal('Changement unique',null,'Changer ?','x',[{t:'Annuler',cls:'ghost'},{t:'Confirmer',cls:'big'}])")]
JS="""()=>{const vis=e=>e.offsetParent&&e.getBoundingClientRect().width>0,sel='button:is(.big,.top1,.win,.ghost,.ghost2,.lose,.defeat)',L=[...document.querySelectorAll('#ov '+sel+',.start '+sel)].filter(vis).filter(e=>document.getElementById('ov').hidden||!e.closest('.start'));
return L.map(e=>{const r=e.getBoundingClientRect(),g=document.createRange();g.selectNodeContents(e);const q=g.getBoundingClientRect(),f=parseFloat(getComputedStyle(e).fontSize),p=e.parentElement.getBoundingClientRect();return {t:e.textContent.trim(),x:r.left,y:r.top,w:r.width,h:r.height,q:q.width,f,sc:!!e.closest('.jscr,.obox,.jbox')||r.bottom>innerHeight,W:innerWidth,m:(z=>z?(z.left+z.right)/2:innerWidth/2)((e.closest('.plq .tx')||{getBoundingClientRect(){}}).getBoundingClientRect()),foc:document.activeElement===e}})}"""
N=[0,0];ok=lambda n,x:(N.__setitem__(0,N[0]+1),N.__setitem__(1,N[1]+bool(x)),x or print('ECHEC',n))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for w,h,ph in ((1280,720,0),(1920,1080,0),(2560,1440,0),(1280,577,1)):
        for n,g,f,js in S:
            c=b.new_context(viewport={'width':w,'height':h},service_workers='block');srv.routes(c,ev=True,evo=True,ph=bool(ph))
            if ph:c.add_init_script("document.addEventListener('DOMContentLoaded',()=>document.documentElement.classList.add('ph'))")
            c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:ok(n+' JS '+str(e),0));pg.goto('http://127.0.0.1:8765/index.html');r=run(g) if g else None
            if r and f:f(r)
            pg.evaluate("([r,k])=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}));localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify(k))}",[r,pan()]);pg.reload();pg.wait_for_timeout(600)
            if js:pg.evaluate("s=>{window.__E(s)}",js)
            pg.wait_for_timeout(2200 if n[:2]=='62' else 900);L=pg.evaluate(JS);t=f'{w}x{h} {n} ';ok(t+'boutons trouvés',L or n[:2] in('13','14'))
            for e in L:
                ok(t+e['t']+' texte entier',e['q']<=e['w']-e['f']);ok(t+e['t']+' hauteur',2.1*e['f']<e['h']<2.5*e['f']);ok(t+e['t']+' taille lisible '+str(e['f']),e['f']>=(18 if ph else 14))
                if not e['sc']:ok(t+e['t']+' dans l écran',e['x']>=0 and e['x']+e['w']<=w)
                m=[o for o in L if abs(o['y']-e['y'])<4]
                if len(m)>1:ok(t+e['t']+' même taille',max(o['w'] for o in m)-min(o['w'] for o in m)<2 and max(o['h'] for o in m)-min(o['h'] for o in m)<2)
                if len(m)>1 and e['t'] in('Annuler','Refuser','Changer de champion'):ok(t+'à droite',e['x']==max(o['x'] for o in m))
                if n[:2] not in('20','22','33'):ok(t+e['t']+' rangée centrée',abs((min(o['x'] for o in m)+max(o['x']+o['w'] for o in m))/2-e['m'])<3)
            if n[:2]=='23':ok(t+'le clavier reste sur Annuler',any(e['foc'] and e['t']=='Annuler' for e in L))
            c.close()
    b.close()
print('t_nuitor : %d/%d'%(N[1],N[0]))
