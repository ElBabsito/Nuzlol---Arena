# Drapeau peint dans la pointe (KZ = échelle, 1 = taille de l'image Gemini). Maquette du drapeau peint sur le sommet (pas dans le jeu) : captures et film. NZFONTS ; python3 essai.py sortie planche.webp
import sys,os,json,base64,subprocess
O,PL=sys.argv[1:3];D=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(D));sys.argv=[R+'/tools/captures/inventaire.py'];__file__=sys.argv[0]
exec(open(__file__).read().split("if __name__")[0]);KZ=float(os.environ.get('KZ','1'));U=600/1024/2.5
import re
a=HTML.index('  h+=`<span class="pkh"');b=HTML.index('\n',HTML.index('class="pkf"',a))
W_=160*U*KZ;H_=216*U*KZ;LF=(850+494/1024*600)/2.5-460-38*U*KZ;TP=(20+484/1024*600)/2.5-117-194*U*KZ;uri='data:image/webp;base64,'+base64.b64encode(open(PL,'rb').read()).decode()
HTML=HTML[:a]+"  h+=`<span class=\"pkd\" aria-hidden=\"true\" style=\"--s:${S};left:${fx}px;top:${fy.toFixed(1)}px\"><i></i></span>`;"+HTML[b:]
HTML=HTML.replace('[460.0, 117.0]]','[455.3, 121.5]]');assert '[455.3, 121.5]]' in HTML  # le pointillé finit au pied du mât
CSS=""".pkd{position:absolute;width:calc(%gpx*var(--s));height:calc(%gpx*var(--s));margin:calc(%gpx*var(--s)) 0 0 calc(%gpx*var(--s));pointer-events:none;background:url(%s) 0 0/4000%% 100%%;animation:pkd 2.6s steps(40) infinite}@keyframes pkd{to{background-position:calc(-%gpx*var(--s)) 0}}
.pkd i{position:absolute;left:28.1%%;top:56.7%%;width:36%%;aspect-ratio:1;transform:translate(-50%%,-50%%);border-radius:50%%;background:radial-gradient(closest-side,rgba(255,190,90,.5),rgba(255,170,70,.18) 45%%,transparent);animation:pkl 3.1s ease-in-out infinite}@keyframes pkl{40%%{opacity:.72}55%%{opacity:.95}70%%{opacity:.8}}"""%(W_,H_,TP,LF,uri,W_*40)
k=HTML.rindex('</style>');HTML=HTML[:k]+CSS+HTML[k:]
CK="(()=>{window.__go=()=>document.getAnimations().forEach(a=>a.pause());window.__st=d=>document.getAnimations().forEach(a=>{a.pause();a.currentTime=(a.currentTime||0)+d})})()"
up="document.querySelectorAll('*').forEach(e=>{if(e.scrollHeight>e.clientHeight+500&&e.clientHeight>300)e.scrollTop=0})"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for n,(w,h,g,arch) in {'pc-48':(1920,1080,48,0),'pc-51':(1920,1080,51,0),'pcs-48':(1280,720,48,0),'tel-48':(1280,576,48,1)}.items():
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block',device_scale_factor=2,has_touch=bool(arch),is_mobile=bool(arch));srv.routes(c,evo=True,ph=bool(arch));c.add_init_script(CK);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html')
        r=run(g);noev(r);r['skin'].update(Garen=22);pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1300);pg.evaluate("document.querySelectorAll('.mtn').forEach(e=>e.style.scrollBehavior='auto')");pg.evaluate(up);pg.wait_for_timeout(500);pg.screenshot(path=f'{O}/{n}.png')
        if n=='pc-48' and os.environ.get('FILM'):
            pg.evaluate('__go()');ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','24','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',f'{O}/film.mp4'],stdin=subprocess.PIPE)
            for i in range(125):
                pg.evaluate('__st(1000/24)');ff.stdin.write(pg.screenshot(type='jpeg',quality=93,clip={'x':850,'y':190,'width':640,'height':360}))
            ff.stdin.close();ff.wait()
        c.close()
    b.close()
