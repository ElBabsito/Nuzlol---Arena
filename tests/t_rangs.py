# Rangs en médaillon, couronne, sac de jute, arbre et fil d'or (27/12) : noms, images chargées, rien ne se touche, fil à la bonne place, animation une seule fois, sons, anciennes runs, 3 tailles PC et téléphone en paysage
import srv
from playwright.sync_api import sync_playwright
srv.serve();ok=fail=0
def chk(c,m):
    global ok,fail
    if c: ok+=1
    else: fail+=1;print('ÉCHEC :',m)
T=['Ahri','Yasuo','Warwick','Leona','Mordekaiser'];N=['Néophyte','Légionnaire','Optio','Centurion','Dux Bellorum']
def run(w,fil=None,**k):
    seq=[c for c in w for _ in range(w[c])];n=len(seq)
    r={'f2':1,'n':1,'start':'x','team':T,'dead':[],'active':'Ahri','wins':n,'losses':0,'caps':n//3,'camps':[g for g in(10,20,30,40) if g<=n],'reserve':[],'rerolls':1,'top1':0,'log':[{'c':c,'r':'V','t':'x','h':i+1,**({'top':1} if i%4==0 else {})} for i,c in enumerate(seq)][::-1],'build':{c:'AP' for c in T},'bon':{'bouclier':1},'ev':{'g':n+1,'k':'defi','st':1,'d':{'id':'build'}}}
    if fil is not None:r['fil']=fil
    r.update(k);return r
W0={'Ahri':4,'Yasuo':2,'Warwick':7,'Leona':1}
GEO="""()=>{const q=s=>[...document.querySelectorAll(s)],R=e=>e.getBoundingClientRect(),h=(a,b)=>{a=R(a);b=R(b);return a.left<b.right-1&&b.left<a.right-1&&a.top<b.bottom-1&&b.top<a.bottom-1},o=[];
const I=q('.pnk b,.pnd,.pnx,.pnb,.pnn .pntx,.pnv,.pnev');I.forEach((a,i)=>{const r=R(a);if(r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1)o.push('dehors '+a.className+a.textContent);I.slice(i+1).forEach(b=>h(a,b)&&o.push(a.className+a.textContent+'/'+b.className+b.textContent))});q('.pnk b,.pnd').forEach(a=>q('.pnw').forEach(b=>h(a,b)&&o.push('carte/'+a.textContent)));
q('.pnd').forEach((d,i)=>{const a=R(d),b=R(d.querySelector('.rgi'));if(b.left<a.left+a.width*.2||b.right>a.right-a.width*.2||b.top<a.top+a.height*.18||b.bottom>a.bottom-a.height*.18)o.push('casque hors du cadre '+i)});return o}"""
D="()=>{const p=document.querySelector('.pnas');return p?+p.getAttribute('stroke-dasharray').split(' ')[0]:0}"
IMG="()=>[...document.querySelectorAll('.pnd img,.pnev img')].every(i=>i.complete&&i.naturalWidth>=200)"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for W,H,ph in((1366,768,0),(1600,900,0),(1920,1080,0),(2560,1080,0),(1024,768,0),(873,393,1),(740,360,1)):
        t=f'{W}x{H}';c=b.new_context(service_workers='block',viewport={'width':W,'height':H},**(dict(device_scale_factor=2,is_mobile=True,has_touch=True) if ph else {}));srv.routes(c,ev=True,ph=bool(ph));c.add_init_script('window.__nzSnd=[]')
        pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html')
        fr=lambda:next(f for f in pg.frames if f.query_selector('#cur'))
        def put(r):
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1700);return fr()
        def ouvre(F):F.click('.fb[data-p=team]');F.wait_for_selector('.pscr .pnk')
        st=lambda F:F.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
        F=put(run(W0));chk(F.evaluate("getComputedStyle(document.querySelector('.sac .s1')).visibility")=='hidden' and F.evaluate("document.querySelector('.sac .s0').getBoundingClientRect().width>30"),f'{t} sac fermé')
        F.evaluate("document.getElementById('sac').classList.add('op')");chk(F.evaluate("getComputedStyle(document.querySelector('.sac .s1')).visibility+getComputedStyle(document.querySelector('.sac .s0')).visibility")=='visiblehidden',f'{t} sac ouvert');F.evaluate("document.getElementById('sac').classList.remove('op')")
        # ancienne run : tout est déjà vu, rien ne se rejoue
        ouvre(F);F.wait_for_timeout(500);chk(F.locator('.pfc').count()==0 and st(F)['fil']['Ahri']==4,f'{t} ancienne run : pas d’animation');chk(F.evaluate(IMG),f'{t} images chargées')
        chk([x.strip().lower() for x in F.locator('.pnk b').all_inner_texts()]==[x.lower() for x in N],f'{t} noms');chk(F.locator('.pnk em,.pft').count()==0,f'{t} ni nombre ni losange')
        pos={}
        for n in T:
            F.click(f'.pnw[data-c={n}]');F.wait_for_timeout(250);g=F.evaluate(GEO);chk(not g,f'{t} {n} {g}');pos[n]=F.evaluate(D)
        chk(0==pos['Mordekaiser']<pos['Leona']<pos['Yasuo']<pos['Ahri']<pos['Warwick']==100,f'{t} fil {pos}')
        F.click('.pnw[data-c=Ahri]')
        for i in range(5):
            F.evaluate(f"document.querySelectorAll('.pnk')[{i}].click()");x=F.inner_text('.pnp');q=F.evaluate("(()=>{const r=document.querySelector('.pnp').getBoundingClientRect(),m=document.querySelectorAll('.pnd')[%d].getBoundingClientRect();return [r.left>=0,r.top>=0,r.right<=innerWidth,r.bottom<=innerHeight,r.bottom<=m.top+6||r.top>=m.bottom-6]})()"%i);chk('ncore' not in x and 'victoire' not in x and all(q),f'{t} bulle {i} {x!r} {q}')
        # une victoire de plus, sans rang puis avec rang
        F=put(run(W0,{'Ahri':3,'Yasuo':1,'Warwick':2,'Leona':1,'Mordekaiser':0}));ouvre(F);F.wait_for_timeout(60);a=F.evaluate(D);chk(F.locator('.pfc').count()==1 and a<pos['Ahri']-1,f'{t} Ahri : le fil part de plus loin {a}');chk(F.locator('.pnk.y').count()==3,f'{t} Ahri rang inchangé')
        F.wait_for_function("()=>!document.querySelector('.pfc')",timeout=60000);chk(abs(F.evaluate(D)-pos['Ahri'])<.3,f'{t} Ahri arrivée {F.evaluate(D)}');s=F.evaluate('window.__nzSnd.map(x=>x[0])');chk(F.locator('.pfhit').count()==0 and 'fil-rang' not in s,f'{t} pas de rang')
        F.click('.pnw[data-c=Yasuo]');F.wait_for_timeout(60);chk(F.locator('.pnk.y').count()==1,f'{t} Yasuo encore Néophyte');F.wait_for_selector('.pnk.pfhit',timeout=60000);chk(F.locator('.pnk.y').count()==2 and F.locator('.pnk.z b').inner_text().lower()=='légionnaire',f'{t} Yasuo Légionnaire')
        F.wait_for_function("()=>!document.querySelector('.pfc')",timeout=60000);chk(abs(F.evaluate(D)-pos['Yasuo'])<.01,f'{t} Yasuo arrivée')
        # plusieurs rangs d'un coup, puis changement de champion en route
        F.click('.pnw[data-c=Warwick]');F.wait_for_function("()=>!document.querySelector('.pfc')",timeout=60000);chk(F.locator('.pfhit').count()==3 and F.locator('.pnk.y').count()==5 and F.evaluate(D)==100,f'{t} Warwick : 3 rangs traversés')
        F.click('.pnw[data-c=Ahri]');F.wait_for_timeout(300);chk(F.locator('.pfc').count()==0,f'{t} une seule fois');chk(st(F)['fil']=={'Ahri':4,'Yasuo':2,'Warwick':7,'Leona':1,'Mordekaiser':0},f'{t} mémoire {st(F)["fil"]}')
        F=put(run(W0,{'Ahri':0,'Yasuo':0,'Leona':1}));ouvre(F);F.wait_for_timeout(200);F.click('.pnw[data-c=Yasuo]');F.wait_for_timeout(150);chk(F.locator('.pfc').count()<=1,f'{t} une seule animation');F.click('.pnw[data-c=Leona]');F.wait_for_timeout(400);chk(F.locator('.pfc').count()==0 and F.locator('.pnk.y').count()==1,f'{t} coupée en changeant de champion')
        F.click('.pnw[data-c=Warwick]');F.wait_for_timeout(150);F.click('#fClose');F.wait_for_timeout(400);chk(F.is_hidden('#ov'),f'{t} fermée en route')
        F.click('.fb[data-p=team]');F.wait_for_timeout(300);chk(F.locator('.pfc').count()==0 and F.locator('.pscr').count()==1,f'{t} rouverte')
        chk(not er,f'{t} erreurs {er[:2]}');c.close()
    # premier match d'une nouvelle run, champion échangé déjà gradé, mouvements réduits, son
    c=b.new_context(service_workers='block',viewport={'width':1600,'height':900});srv.routes(c);c.add_init_script('window.__nzSnd=[]');pg=c.new_page();pg.goto('http://127.0.0.1:8765/index.html')
    def P(r):pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1500);pg.mouse.click(5,450);pg.wait_for_timeout(300)
    P(run({'Ahri':1},{}));pg.wait_for_timeout(2500);pg.click('.fb[data-p=team]');pg.wait_for_timeout(60);chk(pg.locator('.pfc').count()==1,'1re victoire d’une nouvelle run');pg.wait_for_timeout(1500);chk('fil' in pg.evaluate('window.__nzSnd.map(x=>x[0])'),'son du fil')
    P(run({'Leona':1,'Yasuo':2},{'Yasuo':1},pb={'Leona':3}));pg.click('.fb[data-p=team]');pg.click('.pnw[data-c=Leona]');pg.wait_for_timeout(80);chk(pg.locator('.pnk.y').count()==3,'arrivée déjà Optio : le fil part de là')
    pg.click('.pnw[data-c=Yasuo]');pg.wait_for_selector('.pfhit',timeout=30000);chk('fil-rang' in pg.evaluate('window.__nzSnd.map(x=>x[0])'),'son du rang')
    pg.emulate_media(reduced_motion='reduce');P(run(W0,{}));pg.click('.fb[data-p=team]');pg.wait_for_timeout(200);chk(pg.locator('.pfc').count()==0 and pg.locator('.pnk.y').count()==3,'mouvements réduits : directement fini')
    chk(pg.evaluate("()=>{const t=document.documentElement.innerHTML;return !/Recrue|Aguerri|Vétéran/.test(t.replace(/<script[\\s\\S]*?<\\/script>/g,''))}"),'plus d’anciens noms');c.close();b.close()
print(f't_rangs : {ok} OK, {fail} échec(s)');raise SystemExit(fail>0)
