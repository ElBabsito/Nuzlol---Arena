# L'armurerie (bonus Stratège, 25/12) : bonus au choix du joueur, 9 armes, noms jamais cachés, prendre / annuler / recharger, 3 tailles PC + téléphone, animations réduites, icône du build dans le cadre des cartes
# NZFONTS, NZSHOTS
import sys,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));_a=sys.argv
SRC=open(A+'/tests/t_paysage.py',encoding='utf8').read().split('\nwith sync_playwright()')[0].replace('os.path.abspath(__file__)',repr(A+'/tests/t_paysage.py'),1);exec(SRC);sys.argv=_a
GEO="""()=>{const R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]},o=[],W=innerWidth,H=innerHeight,on=document.querySelector('.asW.on'),ov=(a,b)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>2&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>2;
const L=[...document.querySelectorAll('.asL')],B=[...document.querySelectorAll('.asR button')].map(R),T=(()=>{const g=document.createRange();g.selectNodeContents(document.querySelector('.rcT h2'));const r=g.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})();
for(const e of [...L.map(R),...B,T])if(e[0]<0||e[1]<0||e[2]>W||e[3]>H)o.push('sorti '+e.map(Math.round));
for(const l of L)for(const b of [...B,T])if(ov(R(l),b))o.push('plaque sous bouton ou titre '+l.textContent);
for(const l of L){const g=document.createRange();g.selectNodeContents(l);if(g.getBoundingClientRect().width>l.clientWidth)o.push('nom trop large '+l.textContent)}
if(on){const a=on.querySelector('.asA img:last-child').getBoundingClientRect();const m=4*W/1440;for(const l of L){const r=R(l);if(Math.min(a.right,r[2])-Math.max(a.left,r[0])>2&&Math.min(a.bottom,r[3])-Math.max(a.top,r[1])>m*2)o.push(on.dataset.b+' touche '+l.textContent+' '+Math.round(Math.min(a.bottom,r[3])-Math.max(a.top,r[1])))}}
document.querySelectorAll('.asW img').forEach(i=>{if(i.complete&&!i.naturalWidth)o.push('image '+i.src)});return o}"""
ARMES=['AP','Tank','Bruiser','Létalité','Tireur','On-hit','AD','Support','Enclume']
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(w,h,r,tel=False,**k):
        c=b.new_context(viewport={'width':w,'height':h},service_workers='block',**(dict(is_mobile=True,has_touch=True,device_scale_factor=2) if tel else {}),**k);srv.routes(c,ev=False,evo=True,ph=tel);pg=c.new_page();pg.on('pageerror',lambda e:chk(False,f'{w}x{h} erreur JS {e}'));pg.goto('http://127.0.0.1:8765/index.html')
        pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(1300);return Jeu(pg) if tel else pg
    st=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    def mkr(n=1,**k):r=run(8,bon={'stratege':n} if n else {},**k);r.pop('ev',None);r['build']={'Garen':'Tank','Yasuo':'AD','Leona':'Support','Jinx':'Tireur','Brand':'AP'};return r
    def ouvre(pg):pg.click('#cur');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(700);pg.click('#evStr');pg.wait_for_selector('.asm');pg.wait_for_timeout(1500)
    for w,h,tel in ((1600,900,0),(1280,720,0),(2560,1080,0),(1920,1080,0),(873,393,1),(800,360,1)):
        tg=f'{w}x{h}{" tel" if tel else ""}';pg=page(w,h,mkr(),bool(tel));pg.click('#cur');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(900)
        # icône du build : entière dans le cadre intérieur de la carte
        z=pg.evaluate("()=>[...document.querySelectorAll('.arc')].map(a=>{const i=a.querySelector('.arg').getBoundingClientRect(),c=a.querySelector('.pnw').getBoundingClientRect(),k=c.width/230;return [(i.left-c.left)/k,(i.top-c.top)/k]})");chk(all(x>=25 and y>=25 for x,y in z),f'{tg} icône dans le cadre {z}');pg.screenshot(path=f'{OUT}/as-{tg}-arene.png')
        chk(pg.is_enabled('#gE'),f"{tg} Stratège au choix : on peut entrer sans l'utiliser")
        pg.click('#evStr');pg.wait_for_selector('.asm');pg.wait_for_timeout(1600);chk(pg.is_disabled('#stOk') and pg.evaluate("getComputedStyle(document.getElementById('stOk')).color")=='rgb(140, 134, 113)',f'{tg} prendre bloqué et gris');g=pg.evaluate(GEO);chk(not g,f'{tg} repos {g}');pg.screenshot(path=f'{OUT}/as-{tg}-repos.png');chk(pg.locator('.asW').count()==9,f'{tg} 9 armes')
        bt=pg.evaluate("()=>[...document.querySelectorAll('.asR button')].map(x=>[x.id,x.getBoundingClientRect().left])");chk([x[0] for x in sorted(bt,key=lambda x:x[1])]==['stOk','stNo'],f'{tg} action à gauche')
        for n in ARMES:
            pg.click(f'.asW[data-b="{n}"]');pg.wait_for_timeout(120);pg.wait_for_function("()=>!document.querySelector('.asm').getAnimations({subtree:true}).some(a=>a.playState==='running')");pg.wait_for_timeout(80);g=pg.evaluate(GEO);chk(not g,f'{tg} {n} {g}');chk(pg.inner_text('#stOk').lower()==f'prendre {n}'.lower(),f'{tg} bouton {n}')
            if w in(1600,873):pg.screenshot(path=f'{OUT}/as-{tg}-{n}.png')
        if tel:a=pg.evaluate(AUD,873/1280);chk(not a['pt'],f'{tg} textes {a["pt"]}')
        pg.click('#stNo');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(900);chk(st(pg)['bon'].get('stratege')==1 and not st(pg).get('gb'),f'{tg} annuler garde le bonus')
        chk(pg.evaluate("!document.getElementById('asV')||getComputedStyle(document.getElementById('asV')).opacity=='0'"),f'{tg} voile levé')
        pg.click('#evStr');pg.wait_for_selector('.asm');pg.wait_for_timeout(1300);pg.click('.asW[data-b="Létalité"]');pg.wait_for_timeout(600);pg.click('#stOk');pg.click('#stOk',force=True,timeout=800) if False else None;chk(st(pg)['gb']['b']=='Létalité' and not st(pg).get('bon',{}).get('stratege'),f'{tg} pris tout de suite')
        pg.wait_for_timeout(4200);chk(pg.locator('.arn.p1').count()==1 and pg.locator('#evStr').count()==0 and 'Létalité' in pg.inner_text('.arB'),f'{tg} retour arène');chk(all('létalité'==x.lower() for x in pg.locator('.ars b').all_inner_texts()),f'{tg} build sous les champions');pg.context.close()
    # chaque arme forgée jusqu'au bout ; double appui ; rechargement pendant l'animation ; 2 bonus = 1 par game
    for n in ARMES:
        pg=page(1280,720,mkr(2));ouvre(pg);pg.click(f'.asW[data-b="{n}"]');pg.wait_for_timeout(500);pg.dblclick('#stOk');pg.wait_for_timeout(1000);pg.screenshot(path=f'{OUT}/as-forge-{n}.png')
        if n=='AD':pg.reload();pg.wait_for_timeout(1300);pg.click('#cur')
        else:pg.wait_for_timeout(2600)
        pg.wait_for_selector('.arn.p1',timeout=15000);pg.wait_for_timeout(500);s=st(pg);chk(s['gb']=={'g':8,'b':n} and s['bon']['stratege']==1 and pg.locator('#evStr').count()==0,f'{n} forgé, un seul bonus dépensé {s["gb"]} {s["bon"]}');pg.context.close()
    # sans le bonus, avec un défi au build tiré au sort : pas de bandeau
    pg=page(1280,720,mkr(0));pg.click('#cur');pg.wait_for_selector('.arn.p1');chk(pg.locator('#evStr').count()==0,'sans bonus');pg.context.close()
    # entrer sans l'utiliser garde le bonus
    pg=page(1280,720,mkr());pg.click('#cur');pg.wait_for_selector('.arn.p1');pg.wait_for_timeout(600);pg.click('#gE');pg.wait_for_selector('.arn.p2',timeout=20000);chk(st(pg)['bon']['stratege']==1,'bonus gardé si non utilisé');pg.context.close()
    # animations réduites, fenêtre étroite (ancienne liste)
    pg=page(1280,720,mkr(),reduced_motion='reduce');ouvre(pg);pg.click('.asW[data-b=Tank]');pg.click('#stOk');pg.wait_for_timeout(500);chk(st(pg)['gb']['b']=='Tank' and pg.locator('.arn').count()==1,'animations réduites');pg.context.close()
    b.close()
  print(f'{n_-len(ko_)}/{n_} OK' if ko_ else f'{n_} vérifications, tout vert');sys.exit(bool(ko_))
