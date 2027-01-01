# mise à jour de l'appli : les nouveaux sons doivent être là dès le premier lancement (compare la version en ligne et la branche)
import subprocess,os,shutil,threading,http.server,functools
from playwright.sync_api import sync_playwright
R='/home/claude/nuzlol---arena';W='/tmp/pwa/site'
def pose(ver,son,idx,sw):
    shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'/snd')
    for f in os.listdir(R):
        if f not in('.git','snd','index.html','sw.js'):os.symlink(f'{R}/{f}',f'{W}/{f}')
    for f in os.listdir(R+'/snd'):os.symlink(f'{R}/snd/{f}',f'{W}/snd/{f}')
    os.remove(W+'/snd/ar-sort.mp3');shutil.copy(son,W+'/snd/ar-sort.mp3');open(W+'/index.html','w').write(idx.replace("if(S.run&&S.run.rez){delete S.run.rez;save()}","if(S.run&&S.run.rez){delete S.run.rez;save()}\nwindow.__E=s=>eval(s);"));open(W+'/sw.js','w').write(sw.replace("V='nz-v51'",f"V='{ver}'"))
g=lambda f:subprocess.run(['git','show','origin/main:'+f],cwd=R,capture_output=True,text=True).stdout
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(*a):pass
    def end_headers(s):s.send_header('Cache-Control','max-age=600');super().end_headers()
S=http.server.ThreadingHTTPServer(('127.0.0.1',8777),functools.partial(H,directory=W));threading.Thread(target=S.serve_forever,daemon=True).start()
A,B=R+'/snd/tap.mp3',R+'/snd/ar-sort.mp3'
D="window.__E(\"ABUF['ar-sort']?+ABUF['ar-sort'].duration.toFixed(2):null\")"
def ouvre(c,ms=9000):
    p=c.new_page();p.goto('http://127.0.0.1:8777/index.html');p.wait_for_timeout(500);p.mouse.click(5,5);p.wait_for_timeout(1500);d0=p.evaluate(D);p.wait_for_timeout(ms);r=(d0,p.evaluate(D),p.evaluate("caches.keys()"));p.close();return r
with sync_playwright() as q:
    for nom,idx,sw in(('AVANT (en ligne)',g('index.html'),g('sw.js')),('CORRIGÉ',open(R+'/index.html').read(),open(R+'/sw.js').read())):
        d=f'/tmp/pwa/p{len(nom)}';shutil.rmtree(d,ignore_errors=True);c=q.chromium.launch_persistent_context(d,args=['--autoplay-policy=no-user-gesture-required'])
        pose('nz-t1',A,idx,sw);ouvre(c);x=ouvre(c,2000);print(nom,'ancienne version :',x)
        pose('nz-t2',B,idx,sw);print('  1er lancement après mise à jour (début, après 9 s) :',ouvre(c));print('  2e lancement :',ouvre(c,1500));c.close()
