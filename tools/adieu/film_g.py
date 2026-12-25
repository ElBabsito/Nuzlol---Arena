import os,sys,re,base64,subprocess,json
R='/home/claude/nuzlol---arena';os.environ['NZFONTS']='/home/claude/f/node_modules/@fontsource/cinzel/files';os.environ['NZROOT']=R;os.environ['NZSHOTS']='/tmp/ad';os.makedirs('/tmp/ad',exist_ok=True)
MODE,VS=sys.argv[1],sys.argv[2];W,H=(1280,577) if len(sys.argv)>3 else (1600,900)
CLK=re.search(r'CLK=r"""(.*?)"""',open(R+'/tools/film/film_arene.py').read(),re.S)[1]
exec(open(R+'/tools/film/essai.py').read())
SRC=open(R+'/index.html').read()
def rep(a,b):
    global SRC;assert SRC.count(a)==1,(a,SRC.count(a));SRC=SRC.replace(a,b)
rep("if(S.run&&S.run.rez){delete S.run.rez;save()}","if(S.run&&S.run.rez){delete S.run.rez;save()}\nwindow.__E=s=>eval(s);")
rep("const HX=474.5,HY=631-484-Y;if(H){","window.__ADh&&window.__ADh(x,q);const HX=474.5+(window.__HXo||0),HY=631-484-Y;if(H){")
rep("if(HN){g.globalCompositeOperation='source-over'","window.__ADl&&window.__ADl(g,dot);if(HN){g.globalCompositeOperation='source-over'")
rep("hx.end(k);setTimeout(()=>B.classList.contains('fin')","hx.end(k);if(k==='d'&&window.__AD){window.__AD();return}setTimeout(()=>B.classList.contains('fin')")
rep("else{if(q<.95){y=152*sm(.1,.8,q)+(q>.8?Math.sin(q*90)*1.6:0)}else{const z=q-.95,h=152-3800*z*z;y=z<.2&&h>0?h:Math.max(0,15*Math.abs(Math.sin((q-1.15)*15))*Math.exp(-(q-1.15)*9))}","else{if(q<2.29){const u=sm(.15,1.5,q);y=330*u+(u>0&&u<1?Math.abs(Math.sin(u*24))*3:0)}else{const z=q-2.29,h=330-7500*z*z;y=z<.21&&h>0?h:Math.max(0,15*Math.abs(Math.sin((q-2.5)*15))*Math.exp(-(q-2.5)*9))}")
rep("l=.42+.3*sm(.1,.8,q)*(1-sm(.95,1.15,q))-.34*sm(1.1,1.35,q);f=.86+.15*sm(.1,.8,q)-.62*sm(1.12,1.5,q)}","l=.42+.3*sm(.1,1.4,q)*(1-sm(2.3,2.5,q))-.34*sm(2.45,3.3,q);f=.86+.15*sm(.1,1.4,q)-.62*sm(2.47,3.4,q)}")
rep("if((k==='d'||k==='e')&&q>1.15&&!hit)","if((k==='d'||k==='e')&&q>(k==='d'?2.5:1.15)&&!hit)")
rep("z=kd?q-1.15:","z=kd?q-(k==='d'?2.5:1.15):")
rep("sm(2.47,3.4,q)}","sm(2.47,3.4,q);if(window.__SH&&q>6.9){const u=sm(7.05,8.25,q);y=404*u+(u>0&&u<1?Math.abs(Math.sin(u*26))*4:0);l+=.95*sm(7.15,8.85,q);f+=.9*sm(7.15,8.65,q)}}")
NICK=os.environ.get('NICK','')
SEED="(()=>{let s=12345;Math.random=()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}})();"
rr=run(8,bon={});rr.pop('ev');rr['active']='Jinx';rr.update(nick={'Jinx':NICK}) if NICK else None;rr['ar']={'g':8,'c':'Jinx'}
def page(b,clk=True):
    c=b.new_context(viewport={'width':W,'height':H},service_workers='block')
    if clk:c.add_init_script(CLK)
    srv.routes(c,ev=True,evo=True,ph=W==1280)
    c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=SRC));pg=c.new_page();pg.on('pageerror',lambda e:print('ERR',e));pg.goto('http://127.0.0.1:8765/index.html')
    pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",rr);pg.reload();pg.wait_for_timeout(1200);return c,pg
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    c,pg=page(b,False);pg.evaluate("""()=>{const h=__E("pnCard('Jinx')").replace(/^<button/,'<span').replace(/<\\/button>$/,'</span>');const d=document.createElement('div');d.innerHTML='<div class="rc arn p2" style="background:none;position:fixed;inset:0;--u:4.02px;--m:'+(600/166)+'px;"><span class="sth" id="K" style="animation:none;left:0;margin:0;bottom:auto;top:0">'+h+'</span></div>';document.body.style.cssText='background:none!important';document.documentElement.style.cssText='background:none!important';[...document.body.children].forEach(e=>e.style.display='none');document.body.appendChild(d);const s=document.createElement('style');s.textContent='html,body,body::before,body::after{background:none!important}.arn::after{display:none}';document.head.appendChild(s)}""")
    pg.set_viewport_size({'width':700,'height':1000});pg.wait_for_timeout(900);k=pg.locator('#K').bounding_box();print(k)
    pg.screenshot(path='/tmp/ad/card.png',omit_background=True,clip=k);c.close()
    CARD='data:image/png;base64,'+base64.b64encode(open('/tmp/ad/card.png','rb').read()).decode();LEAD=[];SHI='data:image/png;base64,'+base64.b64encode(open('/tmp/ad/shield.png','rb').read()).decode()
    for V in VS:
        c,pg=page(b);pg.evaluate("([v,k,s,t])=>{window.__V=v;window.__CARD=k;window.__SH=%s;window.__SHI='%s';window.__TXT=t;eval(s)}"%("1" if V=="S" else "0",SHI),[V,CARD,open('/home/claude/w/ad/grille.js').read(),"<h2>Sauvée</h2>" if V=="S" else f"<h2>{NICK or 'Jinx'}</h2><p>est tombée</p>"])
        pg.evaluate("__E('gameMenu()')");pg.wait_for_selector('.st');pg.wait_for_timeout(700);pg.click('.st[data-p="5"]');pg.wait_for_timeout(600)
        pg.evaluate(SEED+"window.__vt0(performance.now());window.__on=1;window.__log.length=0");pg.wait_for_timeout(150);cd=c.new_cdp_session(pg);F=[]
        V0=pg.evaluate('__vtn()');z=pg.locator('#gV').bounding_box();cx,cy=z['x']+z['width']/2,z['y']+z['height']/2
        PRE=20;IMP=PRE+17;N=IMP+int((11.2 if V=='S' else 9)*30)
        KEEP=set(range(int(os.environ.get('FROM','0')),N)) if MODE=='film' else {IMP+int(30*z) for z in ((3.3,4,4.2,4.35,4.7,5.1,5.7,6.3,6.9,7.4,7.9,8.3,8.7,9.2,10.8) if V=='S' else (6.8,8.5))}
        for i in range(N):
            if i==PRE:pg.evaluate("document.querySelector('#gV').click()")
            u=min(1,i/14);u=u*u*(3-2*u)
            pg.evaluate("([x,y,d,h])=>{__cur(x,y,d);if(h)document.getElementById('__c').style.display='none';__step(1000/30)}",[W*.62+(cx-W*.62)*u,H*.6+(cy-H*.6)*u,int(PRE-3<=i<PRE+1),int(i>PRE+24 or W==1280)])
            if i in KEEP:
                if MODE=='film' and V!=VS[0] and i<IMP-2:F.append(LEAD[i]);continue
                im=base64.b64decode(cd.send('Page.captureScreenshot',{'format':'jpeg','quality':93})['data']);F.append(im)
                if V==VS[0]:LEAD.append(im)
        d=f'/tmp/ad/{MODE}{W}-{V}';subprocess.run(['rm','-rf',d]);os.makedirs(d)
        for i,im in enumerate(F):open(f'{d}/{i:04}.jpg','wb').write(im)
        json.dump([N,pg.evaluate('__log'),V0],open(d+'.json','w'));print(V,N,pg.evaluate('__log'),V0);c.close()
    b.close()
