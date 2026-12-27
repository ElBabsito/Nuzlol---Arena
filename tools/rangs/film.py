import sys,json,os
os.environ['NZROOT']='/home/claude/mq/jeu';os.environ['NZSHOTS']='/home/claude/mq/shots';os.environ['NZFONTS']='/home/claude/mq/package/files'
sys.path.insert(0,'/home/claude/nuzlol---arena/tests')
import srv;from playwright.sync_api import sync_playwright
srv.serve();T=['Warwick','Ahri','Mordekaiser','Leona','Yasuo']
def run(w):
    seq=[c for c in w for _ in range(w[c])];n=len(seq);log=[{'c':c,'r':'V','t':'x','h':i+1,**({'top':1} if i%4==0 else {})} for i,c in enumerate(seq)][::-1]
    return {'f2':1,'n':1,'start':'x','team':T,'dead':[],'active':T[0],'wins':n,'losses':0,'caps':n//3,'camps':[10],'reserve':[],'rerolls':1,'top1':0,'log':log,'build':{c:'AP' for c in T},'bon':{'bouclier':1},'ev':{'g':n+1,'k':'defi','st':1,'d':{'id':'build'}}}
CLK=r"""(()=>{let VT=0,id=1;const Q=new Map,TT=new Map;window.__on=0;const RA=window.requestAnimationFrame.bind(window),ST=window.setTimeout.bind(window);window.__log=[];window.__nzSnd={push(x){window.__log.push([x[0],VT])}};
const oR=window.requestAnimationFrame;window.requestAnimationFrame=f=>{if(!window.__on)return RA(f);Q.set(++id,f);return id};window.cancelAnimationFrame=i=>Q.delete(i);
window.setTimeout=(f,d,...a)=>{if(!window.__on)return ST(f,d,...a);TT.set(++id+1e6,[VT+(+d||0),f,a]);return id+1e6};const oc=window.clearTimeout.bind(window);window.clearTimeout=i=>{if(!TT.delete(i))oc(i)};
window.__vtn=()=>VT;const PN=performance.now.bind(performance);performance.now=()=>window.__on?VT:PN();window.__vt0=v=>{VT=v+40};window.__step=d=>{VT+=d;[...TT].filter(([,z])=>z[0]<=VT).sort((a,b)=>a[1][0]-b[1][0]).forEach(([i,z])=>{TT.delete(i);z[1](...z[2])});const L=[...Q.values()];Q.clear();L.forEach(f=>f(VT));document.getAnimations().forEach(a=>{if(!a.__p){a.__p=1;a.pause();if(a.currentTime==null)a.currentTime=0}else{const e=a.effect&&a.effect.getComputedTiming().endTime,c=a.currentTime+d;if(e!=null&&isFinite(e)&&c>=e){a.currentTime=e;a.finish()}else a.currentTime=c}})};
window.__cur=(x,y,dn)=>{let c=document.getElementById('__c');if(!c){c=document.createElement('div');c.id='__c';c.style.cssText='position:fixed;z-index:99999;pointer-events:none;width:26px;height:34px';c.innerHTML='<svg viewBox="0 0 26 34"><path d="M2 2v24l6-5 5 11 5-2-5-11h8z" fill="#fff" stroke="#111" stroke-width="2"/></svg>';document.body.appendChild(c)}c.style.left=x+'px';c.style.top=y+'px';c.style.transform=dn?'scale(.82)':''}})()"""

import subprocess,base64
W,H=1600,900
R=run({'Yasuo':2,'Warwick':7,'Ahri':4});R['active']='Ahri';R['fil']={'Ahri':3,'Yasuo':1,'Warwick':6,'Leona':0,'Mordekaiser':0}
R['team']=['Ahri','Yasuo','Warwick','Mordekaiser','Leona']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,ev=True)
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",R);pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,500);pg.wait_for_timeout(2500)
    pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");V0=pg.evaluate('__vtn()')
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','film.mp4'],stdin=subprocess.PIPE)
    st={'x':W*.6,'y':H*.6,'n':0};cd=c.new_cdp_session(pg)
    def fr(n,dn=0):
        for _ in range(n):
            pg.evaluate("([x,y,d])=>{__cur(x,y,d);__step(1000/30)}",[st['x'],st['y'],dn]);ff.stdin.write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']));st['n']+=1
    def clic(s,after):
        z=pg.locator(s).bounding_box();x,y=z['x']+z['width']/2,z['y']+z['height']/2;x0,y0=st['x'],st['y']
        for i in range(1,15):
            u=i/14;u=u*u*(3-2*u);st['x']=x0+(x-x0)*u;st['y']=y0+(y-y0)*u;pg.mouse.move(st['x'],st['y']);fr(1)
        pg.mouse.down();fr(3,1);pg.mouse.up();fr(after)
    fr(12);clic('.fb[data-p=team]',2);
    if pg.locator('.pnw.on').get_attribute('data-c')!='Ahri':print('ouvre sur',pg.locator('.pnw.on').get_attribute('data-c'))
    fr(100);clic('.pnw[data-c=Yasuo]',118);clic('.pnw[data-c=Warwick]',135)
    ff.stdin.close();ff.wait();L=pg.evaluate('window.__log');print(st['n'],L);json.dump([st['n'],L,V0],open('film.json','w'));b.close()
S='/home/claude/mq/jeu/snd/';n,l,v0=json.load(open('film.json'));l=[z for z in l if os.path.exists(S+z[0]+'.mp3') and z[0] not in('amb','vent','feu')];d=n/30;inp=['-i','film.mp4','-stream_loop','-1','-i',S+'amb.mp3'];f=[f'[1:a]atrim=0:{d},volume=0.25[m0]'];k=['[m0]']
for i,(s,t) in enumerate(l):inp+=['-i',S+s+'.mp3'];f.append(f'[{i+2}:a]adelay={max(0,int(t-v0))}:all=1[s{i}]');k.append(f'[s{i}]')
f.append(''.join(k)+f'amix=inputs={len(k)}:normalize=0:duration=longest,atrim=0:{d},alimiter=limit=.95:level=0,afade=t=out:st={d-.5}:d=0.5,aresample=44100[a]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ac','2','-t',str(d),'-movflags','+faststart','Fil dor - video.mp4'],check=True)
