# Film de la maquette du livre : python3 film.py sortie.mp4
import os,sys,subprocess,random
F=sys.argv[1];os.environ['SEUL']='0';sys.argv=['essai.py','/tmp'];_d=os.path.dirname(os.path.abspath(__file__));__file__=_d+'/essai.py';exec(open(__file__).read())
FPS=24;son=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']);g=ouvre(b,1280,720,0,1);g.evaluate('dexOpen(null)');g.wait_for_timeout(1500)
    g.evaluate("""()=>{const c=document.createElement('div');c.id='cur0';c.innerHTML='<svg width="26" height="30" viewBox="0 0 20 24"><path d="M2 1l15 13-7 1 4 7-3 1-4-7-5 5z" fill="#fff" stroke="#111" stroke-width="1.5"/></svg>';c.style.cssText='position:fixed;z-index:99999;left:0;top:0;pointer-events:none';document.body.appendChild(c);window.__c=(x,y)=>c.style.transform=`translate(${x}px,${y}px)`;window.__st=d=>document.getAnimations().forEach(a=>{if(a.playState==='finished')return;a.pause();const e=a.effect.getComputedTiming().endTime,t=(a.currentTime||0)+d;if(t>=e)a.finish();else a.currentTime=t})}""")
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','19','-pix_fmt','yuv420p','/tmp/muet.mp4'],stdin=subprocess.PIPE);n=0;P=[900,640]
    def im(k=1):
        global n
        for _ in range(k):
            g.evaluate('__st(1000/%d)'%FPS);g.wait_for_timeout(12);ff.stdin.write(g.screenshot(type='jpeg',quality=93));n+=1
    def va(sel,k=16,i=0):
        r=g.locator(sel).nth(i).bounding_box();x,y=r['x']+r['width']/2,r['y']+r['height']/2;a=list(P)
        for q in range(1,k+1):
            t=q/k;t=t*t*(3-2*t);P[0]=a[0]+(x-a[0])*t;P[1]=a[1]+(y-a[1])*t;g.mouse.move(*P);g.evaluate('([x,y])=>__c(x,y)',P);im()
    def clic(s=None):
        if s:son.append((n/FPS,s))
        g.mouse.down();g.mouse.up()
    fl=lambda:'flip%d'%random.randint(1,6)
    im(18);va('#dxb');clic(fl());im(34);va('#dxa');clic(fl());im(30);va('.vg[data-c=Ahri]');im(6);clic(fl());im(40)
    va('.ct[data-j]',14,2);im(8);clic(fl());im(44);clic('card');im(16);va('#dxX');clic(fl());im(30)
    va('.vg[data-c=Azir]');clic(fl());im(40);ff.stdin.close();ff.wait();b.close()
A=[];X=''
for i,(t,s) in enumerate(son):A+=['-i',R+f'/snd/{s}.mp3'];X+=f'[{i+1}]adelay={int(t*1000)}:all=1[s{i}];'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/muet.mp4']+A+['-filter_complex',X+''.join(f'[s{i}]' for i in range(len(son)))+f'amix={len(son)}:normalize=0,apad[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-shortest','-movflags','+faststart',F]);print(n/FPS,son)
