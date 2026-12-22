# helpers partagés : serveur de fichiers + routes (police, images manquantes)
import os,threading,http.server,functools,socketserver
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
def routes(ctx,ev=False,inv=False,evo=False):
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
