# son d'une évolution (fabriqué par evo.js) rendu dans un fichier, pour les films. python3 evoson.py sortie.wav element genre
import os,sys,base64,numpy as np
from scipy.io import wavfile
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));OUT,EL,K=sys.argv[1:4]
import http.server,socketserver,threading,functools
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    log_message=lambda *a:None
s=socketserver.ThreadingTCPServer(('127.0.0.1',8790),functools.partial(H,directory=R));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('http://127.0.0.1:8790/manifest.webmanifest');pg.add_script_tag(url='http://127.0.0.1:8790/evo.js')
    d=pg.evaluate("""async([el,k])=>{const c=new OfflineAudioContext(2,44100*9,44100),B={};for(const n of['forge','feu','shiny','vent'])B[n]=await c.decodeAudioData(await(await fetch('/snd/'+n+'.mp3')).arrayBuffer());NZEVO.sons(c,c.destination,B);NZEVO.partition({el,k,e:0,bois:true});const r=await c.startRendering(),o=[];for(const i of[0,1]){const u=new Uint8Array(r.getChannelData(i).buffer);let s='';for(let j=0;j<u.length;j+=32768)s+=String.fromCharCode(...u.subarray(j,j+32768));o.push(btoa(s))}return o}""",[EL,K]);b.close()
x=np.stack([np.frombuffer(base64.b64decode(z),np.float32) for z in d],1);print('crête',np.abs(x).max());wavfile.write(OUT,44100,x)
