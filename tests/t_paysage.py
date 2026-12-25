# Téléphone en paysage (25/12) : la version PC telle quelle, page de 1280 px. Écrans, textes lisibles, boutons entiers, portrait, rotation, plein écran, vraie game au doigt.
# NZSUITE=parcours : sans la revue des écrans. NZFONTS, NZSHOTS ; NZSIZES="873x393,800x360,915x412" (tailles d'écran en paysage)
import sys,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));_a=sys.argv;os.environ['NZROOT']=A
SRC=open(A+'/tools/captures/inventaire.py').read().split('if __name__')[0].replace('os.path.abspath(__file__)',repr(A+'/tools/captures/inventaire.py'));sys.argv=['t_paysage.py'];exec(SRC);import socketserver;socketserver.BaseServer.handle_error=lambda *a:None;sys.argv=_a
OUT=srv.SHOTS;ko_=[];n_=0
def chk(c,m):
    global n_;n_+=1
    if not c: ko_.append(m);print('ECHEC',m,flush=True)
MIN=9.5  # pixels réels sur le Poco F3 (873 de large) ; ailleurs, à proportion
AUD="""k=>{const pt=[],co=[],H=innerHeight,W=innerWidth,vis=(e,b)=>{const s=getComputedStyle(e);if(!b.width||s.visibility=='hidden')return false;for(let x=e;x;x=x.parentElement)if(+getComputedStyle(x).opacity<.05)return false;return true};
const R=!document.getElementById('ov').hidden?document.getElementById('ov'):document.body,w=document.createTreeWalker(R,4),L=[];let n;
while(n=w.nextNode()){const e=n.parentElement;if(!n.data.trim()||e.closest('style,script,.phr,svg,.mtn,sup,.st'))continue;const q=document.createRange();q.selectNode(n);const b=q.getBoundingClientRect();if(!vis(e,b))continue;const f=parseFloat(getComputedStyle(e).fontSize)*k;if(f<%s)pt.push(n.data.trim().slice(0,24)+' '+f.toFixed(1));L.push([n.data.trim().slice(0,24),b])}
for(const [t,b] of L)if(b.left<-2||b.right>W+2||b.top<-2||b.bottom>H+2)co.push(t);
const ch=[];for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1],x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>3&&y>5)ch.push(L[i][0]+' / '+L[j][0])}
R.querySelectorAll('button').forEach(e=>{const b=e.getBoundingClientRect();if(vis(e,b)&&(b.left<-2||b.right>W+2||b.top<-2||b.bottom>H+2))co.push('bouton '+(e.id||e.className))});
return {vp:W,pt,co,ch}}"""%MIN
# écrans refaits (aux normes du téléphone) ; les autres attendent la refonte : seulement ouverts, sans erreur
NEW=('00','01','02','03','04','05','30','32','33','34','40','41','42','43','50','51','53','54')
OLD=('06','08','09','10','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29')
SZ=[tuple(map(int,z.split('x'))) for z in os.environ.get('NZSIZES','873x393,800x360,915x412').split(',')]
class Jeu:
    # page du téléphone : les appels vont au cadre du jeu, sauf ceux de la page elle-même
    def __init__(s,pg):s.pg=pg;pg.wait_for_selector('#jeu',state='attached');s.f=pg.query_selector('#jeu').content_frame();s.f.wait_for_load_state()
    def __getattr__(s,k):return getattr(s.pg if k in('screenshot','context','wait_for_timeout','set_viewport_size','touchscreen','close') else s.f,k)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(w,h,r=None,ph=True,ev=True,k='',**o):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=True,has_touch=True,service_workers='block',**o);srv.routes(c,ev=ev,evo=True,ph=ph);c.route(lambda u:'index.html' in u,lambda q:q.fulfill(status=200,content_type='text/html',body=HTML))
        c.add_init_script("window.__lk='';try{screen.orientation.lock=o=>{window.__lk=o;return Promise.resolve()}}catch(e){}")
        pg=c.new_page();pg.on('pageerror',lambda e:chk(False,f'{k} erreur JS {e}'));pg.goto('http://127.0.0.1:8765/index.html')
        pg.evaluate("([r,k])=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}));localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify(k))}",[r,pan()]);pg.reload();pg.wait_for_timeout(1300);return Jeu(pg) if ph else pg
    st=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    for w,h in (SZ if os.environ.get('NZSUITE')!='parcours' else []):
        for n,g,f,js in S:
            z=n[:2]
            if z not in NEW and not(z in OLD and (w,h)==SZ[0]):continue
            r=run(g) if g else None
            if r and f:f(r)
            k=f'{w}x{h} {n}';pg=page(w,h,r,k=k)
            if js in('START','DUO'):pg.tap('#start');pg.wait_for_timeout(1500)
            elif js:pg.evaluate('s=>window.__E(s)',js)
            pg.wait_for_timeout(2600);a=pg.evaluate(AUD,873/1280);chk(a['vp']==1280,f'{k} largeur {a["vp"]}')
            if z in NEW:
                chk(not a['pt'],f'{k} trop petit {a["pt"]}');chk(not a['co'],f'{k} coupé {a["co"]}');chk(not a['ch'],f'{k} se chevauche {a["ch"]}')
            pg.screenshot(path=f'{OUT}/pay-{w}x{h}-{n}.png');pg.context.close()
    W,H=SZ[0]
    # portrait : l'écran couvre tout et bloque les appuis ; rotation : le jeu est à sa place ; puis retour
    pg=page(H,W,run(9),k='portrait');chk(pg.pg.is_visible('.phr'),'portrait : message');q=pg.pg.evaluate("()=>{const r=document.querySelector('.phr').getBoundingClientRect(),h=document.querySelector('.phr h1').getBoundingClientRect(),t=document.elementFromPoint(innerWidth/2,innerHeight*.9);return [r.width>=innerWidth-1,r.height>=innerHeight-1,h.left>=0&&h.right<=innerWidth,!!t.closest('.phr')]}");chk(all(q),f'portrait : couvre {q}');pg.screenshot(path=OUT+'/pay-portrait.png')
    pg.touchscreen.tap(H/2,W/2);pg.wait_for_timeout(300);z=pg.pg.evaluate('[!!document.fullscreenElement,__lk]');chk(z==[True,'landscape'],f"appui : plein écran + paysage {z}")
    pg.pg.evaluate('document.exitFullscreen()');pg.wait_for_timeout(500);pg.set_viewport_size({'width':W,'height':H});pg.wait_for_timeout(900);chk(not pg.pg.is_visible('.phr'),'paysage : message parti');chk(pg.evaluate("()=>{const r=document.getElementById('cur').getBoundingClientRect();return r.top>0&&r.bottom<innerHeight&&r.left>0&&r.right<innerWidth}"),'rotation : game en cours visible')
    for js in ('openTeam()','openCamp()','gameMenu()'):
        r=run(11,camps=[],reserve=['Ahri','Lux']) if 'Camp' in js else run(9);r.pop('ev');pg.context.close();pg=page(W,H,r,ev=False,k='rotation '+js);pg.evaluate('s=>window.__E(s)',js);pg.wait_for_timeout(1200);pg.set_viewport_size({'width':H,'height':W});pg.wait_for_timeout(500);chk(pg.pg.is_visible('.phr'),js+' message');pg.set_viewport_size({'width':W,'height':H});pg.wait_for_timeout(1500);a=pg.evaluate(AUD,873/1280);chk(not a['co'] and not a['ch'],f'{js} après rotation {a}')
    # dans une fenêtre, l'appui ne demande pas le plein écran (un partage a besoin de l'appui)
    pg.tap('.arx');pg.wait_for_timeout(300);chk(not pg.pg.evaluate('!!document.fullscreenElement'),'pas de plein écran depuis une fenêtre');pg.context.close()
    # une vraie game au doigt : montagne, champion, entrée, escalier, victoire
    r=run(8,bon={});r.pop('ev');pg=page(W,H,r,ev=False,k='game');pg.tap('#cur');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(700);chk(pg.pg.evaluate('!!document.fullscreenElement') and pg.evaluate('innerWidth')==1280,'vrai plein écran au premier appui, largeur gardée');pg.tap('.arc[data-c=Jinx]');pg.wait_for_timeout(300);pg.tap('#gE');pg.wait_for_selector('.arn.p2',timeout=30000);pg.wait_for_timeout(1300);pg.tap('[data-p="2"]');pg.wait_for_timeout(900);a=pg.evaluate(AUD,873/1280);chk(not a['co'] and not a['pt'],f'escalier {a}');pg.screenshot(path=OUT+'/pay-escalier.png');pg.tap('#gV');pg.wait_for_timeout(9000);l=st(pg)['log'][0];chk(l['c']=='Jinx' and l['r']=='V' and l['pl']==2,f'game notée {l}');pg.context.close()
    # 1re place à 2 victoires : couronne, arbre des lignées en deux appuis (montrer, puis prendre), évolution
    r=run(8,bon={});r.pop('ev');pg=page(W,H,r,ev=False,k='évolution');pg.tap('#cur');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(700);pg.tap('.arc[data-c=Jinx]');pg.tap('#gE');pg.wait_for_selector('.arn.p2',timeout=30000);pg.wait_for_timeout(1300);pg.tap('[data-p="1"]');pg.wait_for_timeout(500);pg.tap('#gV');pg.wait_for_selector('.box.bonus button',timeout=20000);pg.wait_for_timeout(500);pg.tap('.box.bonus button');pg.wait_for_selector('.li');pg.wait_for_timeout(1300)
    a=pg.evaluate(AUD,873/1280);chk(not a['co'] and not a['ch'] and not a['pt'],f'arbre {a}');pg.screenshot(path=OUT+'/pay-arbre.png');pg.tap('.li >> nth=1');pg.wait_for_timeout(900);chk(pg.locator('.li.on').count()==1,'arbre : 1er appui montre');pg.tap('.li >> nth=1');pg.wait_for_selector('#evGo',timeout=60000);pg.wait_for_timeout(900);a=pg.evaluate(AUD,873/1280);chk(not a['co'] and not a['ch'],f'évolution {a}');pg.screenshot(path=OUT+'/pay-evolution.png');chk(st(pg)['skin'].get('Jinx'),'skin évolué');pg.context.close()
    # invocation complète : vidéo, cartes face cachée, retournées au doigt, premier starter pris
    c=b.new_context(viewport={'width':W,'height':H},is_mobile=True,has_touch=True,service_workers='block');srv.routes(c,inv=True,evo=True,ph=True);c.add_init_script('window.__nzInvFast=1');q=c.new_page();q.on('pageerror',lambda e:chk(False,f'invocation erreur {e}'));q.goto('http://127.0.0.1:8765/index.html');q.wait_for_timeout(1500);pg=Jeu(q);pg.tap('#start');pg.wait_for_selector('.fdos',timeout=30000);pg.wait_for_timeout(2500);pg.tap('#pkOk');pg.wait_for_timeout(3500);pg.tap('.cw >> nth=0');pg.wait_for_timeout(600);chk(pg.is_enabled('#pkOk'),'invocation : carte choisie au doigt');c.close()
    # hors connexion : la page du téléphone et le jeu viennent du cache
    c=b.new_context(viewport={'width':W,'height':H},is_mobile=True,has_touch=True);q=c.new_page();q.goto('http://127.0.0.1:8765/index.html');q.wait_for_timeout(1500);q.evaluate('navigator.serviceWorker.ready');q.wait_for_timeout(9000);c.set_offline(True)
    for u in ('index.html','tel.html'):
        q.goto('http://127.0.0.1:8765/'+u);q.wait_for_timeout(2500);chk(q.url.endswith('tel.html') and q.locator('#jeu').count()==1 and Jeu(q).locator('#start').is_visible(),'hors connexion '+u)
    c.close()
    # échange chez le voyageur au doigt (glisser reste possible : touch-action des cartes gardé), voix du menu Équipe
    pg=page(W,H,run(7),k='voyageur');pg.evaluate("window.__E('openVoy()')");pg.wait_for_timeout(1800);pg.tap('.voG1:not(.o) .voK >> nth=0');pg.wait_for_timeout(900);chk(pg.is_enabled('#vGo'),'voyageur : champion choisi au doigt');chk(pg.evaluate("getComputedStyle(document.querySelector('.voG1:not(.o) .voK')).touchAction")=='none','glisser au doigt gardé');pg.context.close()
    # ordinateur : rien ne change
    r=run(8,bon={});r.pop('ev');pg=page(W,H,r,ev=False,k='clavier');pg.evaluate("window.__E('openTeam()')");pg.wait_for_timeout(1200);h0=pg.evaluate('innerHeight');pg.evaluate("()=>{const i=document.createElement('input');document.getElementById('ovBody').append(i);i.focus()}");pg.set_viewport_size({'width':W,'height':200});pg.wait_for_timeout(400);chk(pg.evaluate('innerHeight')==h0,'clavier ouvert : le jeu garde sa taille');pg.context.close()
    c=b.new_context(viewport={'width':1600,'height':900},service_workers='block');srv.routes(c,ph=True);pg=c.new_page();pg.goto('http://127.0.0.1:8765/index.html');chk(pg.evaluate("!document.documentElement.classList.contains('ph')&&!document.getElementById('jeu')&&!!document.getElementById('mtn')"),'PC inchangé');c.close()
    b.close()
print(f'{n_-len(ko_)}/{n_} OK' if ko_ else f'{n_} vérifications, tout vert')
sys.exit(bool(ko_))
