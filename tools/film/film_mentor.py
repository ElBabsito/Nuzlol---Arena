# Filme un écran image par image : horloge de la page pilotée (fluide même sans carte graphique), curseur visible, journal des sons pour son.py.
# scénarios du mentor ; usage : python3 film.py a|b (scénarios à adapter en bas : drag, clic, fr) puis python3 son.py
import os
import sys;part=sys.argv[1];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'essai.py')).read()
src=src.replace("srv.serve()",f"srv.serve({8765 if part=='a' else 8766})");exec(src)
import subprocess
PORT=8765 if part=='a' else 8766
if part=='b':
    import inspect
    exec(inspect.getsource(srv.routes).replace('8765','8766'),srv.__dict__)
W,H,FPS=1600,900,30
CLK=r"""(()=>{let VT=0,id=1;const Q=new Map,TT=new Map;window.__on=0;const RA=window.requestAnimationFrame.bind(window),ST=window.setTimeout.bind(window);window.__log=[];window.__nzSnd={push(x){window.__log.push([x[0],VT])}};
const oR=window.requestAnimationFrame;window.requestAnimationFrame=f=>{if(!window.__on)return RA(f);Q.set(++id,f);return id};window.cancelAnimationFrame=i=>Q.delete(i);
window.setTimeout=(f,d,...a)=>{if(!window.__on)return ST(f,d,...a);TT.set(++id+1e6,[VT+(+d||0),f,a]);return id+1e6};const oc=window.clearTimeout.bind(window);window.clearTimeout=i=>{if(!TT.delete(i))oc(i)};
window.__vtn=()=>VT;const PN=performance.now.bind(performance);performance.now=()=>window.__on?VT:PN();window.__vt0=v=>{VT=v+40};window.__step=d=>{VT+=d;[...TT].filter(([,z])=>z[0]<=VT).sort((a,b)=>a[1][0]-b[1][0]).forEach(([i,z])=>{TT.delete(i);z[1](...z[2])});const L=[...Q.values()];Q.clear();L.forEach(f=>f(VT));document.getAnimations().forEach(a=>{if(!a.__p){a.__p=1;a.pause();if(a.currentTime==null)a.currentTime=0}else{const e=a.effect&&a.effect.getComputedTiming().endTime,c=a.currentTime+d;if(e!=null&&isFinite(e)&&c>=e){a.currentTime=e;a.finish()}else a.currentTime=c}})};
window.__cur=(x,y,dn)=>{let c=document.getElementById('__c');if(!c){c=document.createElement('div');c.id='__c';c.style.cssText='position:fixed;z-index:99999;pointer-events:none;width:26px;height:34px';c.innerHTML='<svg viewBox="0 0 26 34"><path d="M2 2v24l6-5 5 11 5-2-5-11h8z" fill="#fff" stroke="#111" stroke-width="2"/></svg>';document.body.appendChild(c)}c.style.left=x+'px';c.style.top=y+'px';c.style.transform=dn?'scale(.82)':''}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);srv.routes(c,ev=True,evo=True)
    pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    r=run(7 if part=='a' else 34,fau={'Garen':'s'} if part=='a' else {},evp={'Garen':3,'Yasuo':5});r['ev']={'g':7 if part=='a' else 34,'k':'surp','st':0,'s':'mentor'}
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,5);pg.wait_for_timeout(1500)
    pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(200);pg.click('.evstep');pg.wait_for_selector('.voG.ok');pg.wait_for_timeout(300)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',f'{OUT}/film_{part}.mp4'],stdin=subprocess.PIPE)
    V0=pg.evaluate('__vtn()')
    st={'x':W*.5,'y':H*.62,'n':0};cd=c.new_cdp_session(pg);import base64
    def fr(n,dn=0):
        for _ in range(n):
            pg.evaluate("([x,y,d])=>{__cur(x,y,d);__step(1000/30)}",[st['x'],st['y'],dn]);ff.stdin.write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':92})['data']));st['n']+=1
    def go(x,y,n=14,dn=0):
        x0,y0=st['x'],st['y']
        for i in range(1,n+1):
            u=i/n;u=u*u*(3-2*u);st['x']=x0+(x-x0)*u;st['y']=y0+(y-y0)*u;pg.mouse.move(st['x'],st['y']);fr(1,dn)
    def ce(s): z=pg.locator(s).bounding_box();return z['x']+z['width']/2,z['y']+z['height']/2
    def clic(s,after): go(*ce(s));pg.mouse.down();fr(3,1);pg.mouse.up();fr(after)
    def drag(s,after): go(*ce(s));pg.mouse.down();fr(3,1);go(*ce('.v0 .voW'),n=24,dn=1);pg.mouse.up();fr(after)
    if part=='a':
        fr(105);clic('[data-t=Leona]',75);clic('[data-t=Garen]',85);go(*ce('.p0'));fr(14);clic('.p1',70);clic('#mGo',112)
    else:
        fr(75);clic('[data-t=Jinx]',70);clic('.p0',66);clic('#mGo',122);fr(int(os.environ.get('NZQ','0')))
    ff.stdin.close();ff.wait();json.dump([st['n'],pg.evaluate('window.__log'),V0],open(f'{OUT}/film_{part}.json','w'));print(part,st['n'],pg.evaluate('window.__log'));b.close()
