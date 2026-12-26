# Film de la maquette, image par image (horloge pilotée) : python3 film.py a|b puis python3 son.py ; NZFONTS, NZSHOTS
import sys,os;part=sys.argv[1];PORT=dict(a=8765,b=8767,c=8768)[part]
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../tests'));A0=sys.argv;sys.argv=['film'];import srv,inspect;sys.argv=A0
if part!='a':srv.serve.__defaults__=(PORT,);exec(inspect.getsource(srv.routes).replace('8765',str(PORT)),srv.__dict__)
# Captures de la maquette : injecte parcours.css et parcours.js dans index.html (NZFONTS, NZSHOTS ; ONLY=noms)
import sys,os,json
D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(D)));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
exec(open(__file__).read().split("if __name__")[0])
# relecture d'une évolution : une croix permet de sortir avant la fin
PVX='''if(o.re){const b=document.createElement('button');b.className='fx pvq'+(o.k==='leg'?' lg':'');b.id='pvQ';b.setAttribute('aria-label','Fermer');b.innerHTML=pnSv('<path d="M6 6l12 12M18 6L6 18"/>');b.onclick=()=>{SFX.tap();N&&(N.coupe(),setTimeout(N.libere,50));o.re()};st.insertBefore(b,st.lastChild)}'''
LJ=json.load(open(R+'/lignees.json'));css=open(D+'/parcours.css').read();js=open(D+'/parcours.js').read()
k=HTML.rindex('</style>');HTML=HTML[:k]+css+HTML[k:]
HTML=HTML.replace('const pnTop=','let pnTop=');HTML=HTML.replace('const pnRew=','let pnRew=');
A1='>Continuer</button>`;\n';assert HTML.count(A1)==1;A3='b.focus({preventScroll:true})};\n    if(!I)';assert HTML.count(A3)==1;HTML=HTML.replace(A3,'(o.re?(b.hidden=true,b.style.display="none",$("pvQ")):b).focus({preventScroll:true})};\n    if(!I)')
A2='const cv=st.firstChild,e=o.x?EVR[o.x]:null;';assert HTML.count(A2)==1;HTML=HTML.replace(A2,A2+PVX)
M2='let PNL=0;function pnAnim';assert M2 in HTML
HTML=HTML.replace(M+'\nwindow.__E=s=>eval(s);',js+'\n'+M+'\nwindow.__E=s=>eval(s);')
T2=['Katarina','Blitzcrank','Corki','Garen','Ahri']
BR='<div class="brand">Nuzlocke Arena</div>';assert BR in HTML;HTML=HTML.replace(BR,'')
def lin(c,i,**b): z=LJ[c]['l'][i];return dict(s=list(z['s']),e=list(z['e']),n=z['n'],**b)
def base():
    r=run(26);noev(r)
    for z in r['log']: z['c']=T2[T.index(z['c'])]
    W={'Katarina':5,'Blitzcrank':7,'Corki':7,'Garen':3,'Ahri':1}
    r.update(team=T2,active='Katarina',build={c:'AP' for c in T2},fz={},pb={c:W[c]-sum(1 for z in r['log'] if z['c']==c and z['r']=='V') for c in T2},
      lin={'Katarina':lin('Katarina',1),'Blitzcrank':lin('Blitzcrank',0),'Corki':lin('Corki',2),'Garen':lin('Garen',0)})
    r['skin']={'Katarina':r['lin']['Katarina']['s'][1],'Blitzcrank':r['lin']['Blitzcrank']['s'][2],'Corki':r['lin']['Corki']['s'][2],'Garen':6}
    r['ux']={'Garen':{'6':['s',0,'acier',3]}};return r

import subprocess,base64,inspect
W,H=1600,900
CLK=r"""(()=>{let VT=0,id=1;const Q=new Map,TT=new Map;window.__on=0;const RA=window.requestAnimationFrame.bind(window),ST=window.setTimeout.bind(window);window.__log=[];window.__nzSnd={push(x){window.__log.push([x[0],VT])}};
const oR=window.requestAnimationFrame;window.requestAnimationFrame=f=>{if(!window.__on)return RA(f);Q.set(++id,f);return id};window.cancelAnimationFrame=i=>Q.delete(i);
window.setTimeout=(f,d,...a)=>{if(!window.__on)return ST(f,d,...a);TT.set(++id+1e6,[VT+(+d||0),f,a]);return id+1e6};const oc=window.clearTimeout.bind(window);window.clearTimeout=i=>{if(!TT.delete(i))oc(i)};
window.__vtn=()=>VT;const PN=performance.now.bind(performance);performance.now=()=>window.__on?VT:PN();window.__vt0=v=>{VT=v+40};window.__step=d=>{VT+=d;[...TT].filter(([,z])=>z[0]<=VT).sort((a,b)=>a[1][0]-b[1][0]).forEach(([i,z])=>{TT.delete(i);z[1](...z[2])});const L=[...Q.values()];Q.clear();L.forEach(f=>f(VT));document.getAnimations().forEach(a=>{if(!a.__p){a.__p=1;a.pause();if(a.currentTime==null)a.currentTime=0}else{const e=a.effect&&a.effect.getComputedTiming().endTime,c=a.currentTime+d;if(e!=null&&isFinite(e)&&c>=e){a.currentTime=e;a.finish()}else a.currentTime=c}})};
window.__cur=(x,y,dn)=>{let c=document.getElementById('__c');if(!c){c=document.createElement('div');c.id='__c';c.style.cssText='position:fixed;z-index:99999;pointer-events:none;width:26px;height:34px';c.innerHTML='<svg viewBox="0 0 26 34"><path d="M2 2v24l6-5 5 11 5-2-5-11h8z" fill="#fff" stroke="#111" stroke-width="2"/></svg>';document.body.appendChild(c)}c.style.left=x+'px';c.style.top=y+'px';c.style.transform=dn?'scale(.82)':''}})()"""

with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block');c.add_init_script(CLK);c.add_init_script("setInterval(()=>{if(window.__on)document.getAnimations().forEach(a=>{if(!a.__p){a.__p=1;a.pause();a.currentTime=0}})},4)");srv.routes(c,evo=True)
    c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto(f'http://127.0.0.1:{PORT}/index.html')
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",base());pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,5);pg.wait_for_timeout(800)
    who='Katarina' if part in 'ac' else 'Blitzcrank'
    pg.evaluate("s=>window.__E(s)",f'loadEvo();openPano("{who}");0');pg.wait_for_timeout(3000)
    pg.evaluate("window.__vt0(performance.now());window.__on=1;window.__log.length=0");V0=pg.evaluate('__vtn()')
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',f'{OUT}/film_{part}.mp4'],stdin=subprocess.PIPE)
    st={'x':W*.4,'y':H*.45,'n':0};cd=c.new_cdp_session(pg)
    def fr(n,dn=0):
        for _ in range(n):
            pg.evaluate("([x,y,d])=>{__cur(x,y,d);__step(1000/30)}",[st['x'],st['y'],dn]);ff.stdin.write(base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':90})['data']));st['n']+=1
    def go(x,y,n=16):
        x0,y0=st['x'],st['y']
        for i in range(1,n+1):
            u=i/n;u=u*u*(3-2*u);st['x']=x0+(x-x0)*u;st['y']=y0+(y-y0)*u;pg.mouse.move(st['x'],st['y']);fr(1)
    def ce(s,fx=.5,fy=.5): z=pg.locator(s).first.bounding_box();return z['x']+z['width']*fx,z['y']+z['height']*fy
    def clic(s,after,att=500,fx=.5,fy=.5): go(*ce(s,fx,fy));pg.mouse.down();fr(3,1);pg.mouse.up();pg.wait_for_timeout(att);fr(after)
    def anim():# jusqu'au bouton Retour
        k=0
        while not pg.locator('#evGo').count() and k<330: fr(1);k+=1
        fr(38)
    if part=='a':
        fr(18);clic('#pnE',125,1200);clic('.gm[data-g="2"]',1,3000);anim();fr(14);clic('#evGo',26,1200)
    elif part=='b':
        fr(16);clic('#pnE',190,1500)
    else:# les 3 façons d'ouvrir l'image
        pg.evaluate("window.__on=0");pg.evaluate("s=>window.__E(s)",'evVoir("Katarina",{});0');pg.wait_for_timeout(2500);pg.evaluate("window.__on=1");st.update(x=W*.5,y=H*.9)
        for v,t in dict(A='A · La carte s’agrandit',B='B · La carte se retourne',C='C · Le rideau d’or').items():
            pg.evaluate("([v,t])=>{window.__pvz=v;let e=document.getElementById('__t');if(!e){e=document.createElement('div');e.id='__t';e.style.cssText='position:fixed;left:24px;bottom:20px;z-index:99998;font:700 27px Cinzel,serif;color:#fff;background:#0B101BE6;border:1px solid #C8A85A;padding:8px 18px;border-radius:8px';document.body.appendChild(e)}e.textContent=t}",[v,t])
            fr(22)
            for n in '21': clic(f'[data-v="{n}"]',34,120);clic('.pvz',20,0,fx=.5,fy=.62)
        pg.evaluate("window.__on=0")
    ff.stdin.close();ff.wait();json.dump([st['n'],pg.evaluate('window.__log'),V0],open(f'{OUT}/film_{part}.json','w'));print(part,st['n'],pg.evaluate('window.__log'));b.close()
