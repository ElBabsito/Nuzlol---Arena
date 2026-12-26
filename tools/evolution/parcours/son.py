# Sons du film : bruitages du jeu + animation d'évolution rendue hors ligne par evo.js (dans NZSHOTS, après film.py a et b)
import sys,os,json,subprocess,base64
D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(D)));S=R+'/snd/';O=os.environ['NZSHOTS'];os.chdir(O);sys.argv=['x'];sys.path.insert(0,R+'/tests');import srv
from playwright.sync_api import sync_playwright
import http.server;http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
srv.serve();F={x:json.load(open(f'film_{x}.json')) for x in 'abc'};B=[n[:-4] for n in os.listdir(S) if n.endswith('.mp3')]
JS="""async([el,k,names])=>{const s=document.createElement('script');s.src='/evo.js';await new Promise(o=>{s.onload=o;document.head.appendChild(s)});const N=window.NZEVO,q={el,k,bois:true,e:0},d=16,a=new OfflineAudioContext(2,44100*d,44100),B={};
for(const n of names)B[n]=await a.decodeAudioData(await(await fetch('/snd/'+n+'.mp3')).arrayBuffer());N.sons(a,a.destination,B);N.partition(q);const r=await a.startRendering(),L=r.getChannelData(0),M=r.getChannelData(1),o=new Int16Array(L.length*2);for(let i=0;i<L.length;i++){o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,M[i]))*32767}let t='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(t)}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for x in 'abc':
        for z,_ in F[x][1]:
            if z.startswith('evo:'):
                pg=b.new_page();pg.goto('http://127.0.0.1:8765/tel.html');_,el,k=z.split(':')[:3];open(z.replace(':','-')+'.raw','wb').write(base64.b64decode(pg.evaluate(JS,[el,k,B])));pg.close()
    b.close()
for x in 'abc':
    n,l,v0=F[x];d=n/30;inp=['-i',f'film_{x}.mp4','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.35[m0]'];k=['[m0]']
    for i,(s,t) in enumerate(l):
        if s.startswith('evo:'):inp+=['-f','s16le','-ar','44100','-ac','2','-i',s.replace(':','-')+'.raw']
        elif os.path.exists(S+s+'.mp3'):inp+=['-i',S+s+'.mp3']
        else:print('sans fichier',s);inp+=['-f','lavfi','-t','0.1','-i','anullsrc=r=44100:cl=stereo']
        f.append(f'[{i+2}:a]atrim=0:16,volume={.25 if s=="vent" else 1},adelay={max(0,int(t-v0))}:all=1[s{i}]');k.append(f'[s{i}]')
    f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},afade=t=out:st={d-.5}:d=0.5,aresample=44100,aformat=channel_layouts=stereo[a]')
    subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(d),f's_{x}.mp4'],check=True)
open('l.txt','w').write("file 's_a.mp4'\nfile 's_b.mp4'\n");os.replace('s_c.mp4','Image en grand A B C.mp4');subprocess.run('ffmpeg -y -loglevel error -f concat -i l.txt -c copy -movflags +faststart "Evolutions animees.mp4"',shell=True,check=True)
