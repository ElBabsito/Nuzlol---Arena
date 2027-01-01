# helpers partagés : serveur de fichiers + routes (police, images manquantes)
import os,sys,threading,http.server,functools,socketserver
HERE=os.path.dirname(os.path.abspath(__file__))
# NZCHROME=/usr/bin/google-chrome : lance ce Chrome au lieu du Chromium de Playwright (pratique quand playwright install est impossible)
if os.environ.get('NZCHROME'):
    from playwright.sync_api._generated import BrowserType
    _launch=BrowserType.launch
    def _l(self,*a,**k):
        k.setdefault('executable_path',os.environ['NZCHROME']);return _launch(self,*a,**k)
    BrowserType.launch=_l
ROOT=os.environ.get('NZROOT',os.path.dirname(HERE))
CACHE=os.path.join(HERE,'.cache')
SHOTS=os.environ.get('NZSHOTS',os.path.join(HERE,'captures'));os.makedirs(SHOTS,exist_ok=True)
def serve(port=8765):
    h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=ROOT)
    pass
    socketserver.TCPServer.allow_reuse_address=True
    s=socketserver.ThreadingTCPServer(('127.0.0.1',port),h);threading.Thread(target=s.serve_forever,daemon=True).start();return s
# Police Cinzel : npm pack @fontsource/cinzel puis décompresser ; chemin via NZFONTS (sinon police de secours)
FD=os.environ.get('NZFONTS','')
FONT=open(os.path.join(FD,'cinzel-latin-700-normal.woff2'),'rb').read() if FD else b''
FONT6=open(os.path.join(FD,'cinzel-latin-600-normal.woff2'),'rb').read() if FD else b''
# Arène en deux temps (25/12) : les anciens tests cliquent encore #gT (1re place), #gW (2e) et #gL (5e, puis « Oui, défaite »).
# Sur PC, ces boutons de test pilotent le vrai parcours (Entrer, place sur l'escalier, Valider), sans attendre les animations. t_arene et les films gardent le vrai écran seul.
ARENE="""(()=>{window.__nzArFast=1;window.__nzFlyFast=1;const go=()=>{const B=document.getElementById('ovBody');if(!B)return;new MutationObserver(()=>{if(!B.classList.contains('arn')||B.querySelector('.tst'))return;const d=document.createElement('div');d.className='tst';d.style.cssText='position:absolute;left:0;top:45%;z-index:9;display:grid;width:30px;opacity:.5';
const q=s=>B.querySelector(s),pl=n=>{if(B.classList.contains('p1'))q('#gE').click();q('.st[data-p="'+n+'"]').click()},b=(id,f)=>{const e=document.createElement('button');e.id=id;e.textContent='.';e.style.cssText='width:30px;height:24px;min-height:0;padding:0';e.onclick=f;d.appendChild(e);return e};
b('gT',()=>{pl(1);q('#gV').click()});b('gW',()=>{pl(2);q('#gV').click()});b('gL',()=>{pl(5);if(!q('.tst .defeat')){const e=b('gO',()=>q('#gV').click());e.className='defeat';e.textContent='Oui, défaite'}});B.appendChild(d)}).observe(B,{childList:true})};document.readyState==='loading'?document.addEventListener('DOMContentLoaded',go):go()})()"""
def routes(ctx,ev=False,inv=False,evo=False,ph=False,tr=False):
    # voyage entre la montagne et les lieux (31/12) : coupé pour les anciens tests ; t_voyage le garde (tr=True)
    # depuis le 31/12, une rencontre ramène à la montagne : les anciens tests font ici le clic du joueur sur la case éveillée (.pret)
    if not tr: ctx.add_init_script("window.__nzNoTr=1;setInterval(()=>{const c=document.querySelector('#cur.pret'),o=document.getElementById('ov');if(c&&o&&o.hidden){c.classList.remove('pret');c.click()}},25)")
    # téléphone en paysage (25/12) : les anciens tests gardent l'ancien affichage du téléphone ; t_paysage essaie le nouveau (ph=True)
    if not ph: ctx.add_init_script('window.__nzNoPh=1')
    if os.path.basename(sys.argv[0]).startswith('t_') and 't_arene' not in sys.argv[0] and 't_paysage' not in sys.argv[0] and 't_armurerie' not in sys.argv[0]: ctx.add_init_script(ARENE)
    # évolutions coupées pour les anciens tests ; t_evolutions et t_runs les gardent (evo=True)
    if not evo: ctx.add_init_script('window.__nzNoEvo=1')
    # invocation (rareté, animation, shiny) coupée pour les anciens tests ; t_invocation la garde (inv=True)
    if not inv: ctx.add_init_script('window.__nzNoInv=1')
    # événements (sanctuaire, défis, surprises) coupés pour les anciens tests ; t_evenements et t_runs les gardent (ev=True)
    if not ev: ctx.add_init_script('window.__nzNoEv=1')
    css="@font-face{font-family:Cinzel;font-weight:700;src:url(https://fonts.gstatic.com/c7.woff2)}@font-face{font-family:Cinzel;font-weight:600;src:url(https://fonts.gstatic.com/c6.woff2)}"
    ctx.route('https://fonts.googleapis.com/**',lambda r:r.fulfill(status=200,content_type='text/css',body=css))
    ctx.route('https://fonts.gstatic.com/c7.woff2',lambda r:r.fulfill(status=200,content_type='font/woff2',body=FONT))
    ctx.route('https://fonts.gstatic.com/c6.woff2',lambda r:r.fulfill(status=200,content_type='font/woff2',body=FONT6))
    def img(r):
        p=r.request.url.split('8765/')[1]
        f=os.path.join(ROOT,p)
        if not os.path.exists(f): f=os.path.join(ROOT,p.split('/')[0],'Thresh.webp')
        r.fulfill(status=200,content_type='image/webp',body=open(f,'rb').read())
    ctx.route('**/art/*.webp',img);ctx.route('**/img/*.webp',img)
    def dd(r):
        u=r.request.url;f=CACHE+'/'+u.split('/champion/')[1].replace('/','_')
        if not os.path.exists(f):
            os.makedirs(CACHE,exist_ok=True)
            import subprocess;code=subprocess.run(['curl','-s','-o',f,'-w','%{http_code}',u],capture_output=True,text=True).stdout
            if code!='200':
                os.path.exists(f) and os.remove(f);return r.fulfill(status=404,body='')
        r.fulfill(status=200,content_type='image/jpeg',headers={'access-control-allow-origin':'*'},body=open(f,'rb').read())
    ctx.route('https://ddragon.leagueoflegends.com/**',dd)
# Réserve de bonus : colonne #bres .bk sur un petit écran, sacoche (#sac) à partir de 1024 px (27/12)
def sac(pg,k):
    """ouvre l'explication de l'objet k"""
    if pg.locator('#sac').count(): pg.click('#sac');pg.wait_for_selector('.zk .zkI');pg.wait_for_timeout(700);pg.click(f'.zk .zkI[data-k={k}]')
    else: pg.click(f'#bres .bk[data-k={k}]')
def sacL(pg):
    """{objet : chiffre affiché ('' si 1)}, puis referme"""
    J="s=>Object.fromEntries([...document.querySelectorAll(s)].map(b=>[b.dataset.k,b.querySelector('i')?b.querySelector('i').textContent:'']))"
    if not pg.locator('#sac').count(): return pg.evaluate(J,'#bres .bk')
    pg.click('#sac');pg.wait_for_selector('.zk');pg.wait_for_timeout(60);r=pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('.zk .zkI')].map(b=>[b.dataset.k,b.querySelector('b').hidden?'':b.querySelector('b').textContent]))");pg.click('#zkQ');pg.wait_for_function("document.getElementById('ov').hidden");return r
