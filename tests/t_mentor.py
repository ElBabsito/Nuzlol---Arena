# mentor : écran PC (élève, leçon), effets, évolution qui suit, reprise, ancien comportement sans e.m. NZSIZES="1280x720,1920x1080,2560x1440"
import sys,os
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));_a=sys.argv;sys.argv=[A+'/tools/film/essai.py'];exec(open(A+'/tools/film/essai.py').read());sys.argv=_a
OUT=srv.SHOTS;ko_=[];n_=0
def chk(c,m):
    global n_;n_+=1
    if not c: ko_.append(m);print('ECHEC',m)
EQ=T
F={'Jinx':'b','Garen':'s','Yasuo':'s'}
def mk(g=7,**k):
    r=run(g,fau=dict(F),evp={'Garen':3,'Yasuo':5});r['ev']={'g':g,'k':'surp','st':0,'s':'mentor'};r.update(k);return r
OV="""()=>{const v=innerWidth,h=innerHeight,o=[];const R=e=>e.getBoundingClientRect();document.querySelectorAll('.mnP>*,.mnB,.mnC,.voK,#mGo,.rcT h2').forEach(e=>{const r=R(e);if(r.width&&getComputedStyle(e).visibility!=='hidden'&&(r.left<-1||r.top<-1||r.right>v+1||r.bottom>h+1))o.push('hors '+e.className+e.tagName)});
document.querySelectorAll('.mnP').forEach(p=>{const q=R(p);[...p.children].forEach(e=>{const r=R(e);if(r.width&&(r.top<q.top-3||r.bottom>q.bottom+3||e.scrollWidth>e.clientWidth+2&&e.clientWidth))o.push('page '+e.textContent)})});const c=R(document.querySelector('.mnC')),k=R(document.querySelector('.voG1')),b=R(document.querySelector('.mnB'));if(c.bottom>k.top)o.push('carte sur cordee');if(b.right>v*.42)o.push('bulle sur visage');document.querySelectorAll('.voK b,.voK small').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)o.push('coupe '+e.textContent)});return o}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    def page(W,H,r,rm=False):
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block',reduced_motion='reduce' if rm else 'no-preference');c.add_init_script('window.__nzEvoFast=20');srv.routes(c,ev=True,evo=True);pg=c.new_page();pg.on('pageerror',lambda e:chk(False,f'erreur JS {e}'))
        pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(900);return pg
    st=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
    op=lambda pg:(pg.click('.evstep'),pg.wait_for_selector('.rcM'))
    for z in os.environ.get('NZSIZES','1280x720,1920x1080,2560x1440').split(','):
        W,H=map(int,z.split('x'))
        for g in (7,34):
            N=f'{z} g{g}';pg=page(W,H,mk(g));op(pg);pg.wait_for_selector('.voG.ok');pg.wait_for_selector('.mnB.in',timeout=9000);chk('jeune ami' in pg.inner_text('.mnB'),N+' phrase');chk(pg.is_disabled('#mGo'),N+' bouton éteint');pg.wait_for_timeout(500);chk(not pg.evaluate(OV),N+f' {pg.evaluate(OV)}');pg.screenshot(path=f'{OUT}/m-{z}-{g}-1.png')
            for c in EQ:
                pg.click(f'[data-t={c}]');pg.wait_for_timeout(1500);o=pg.evaluate(OV);chk(not o,f'{N} {c} {o}');w={'Garen':3,'Yasuo':5,'Leona':0,'Jinx':2,'Brand':0}[c];chk(pg.locator('.mnR i.y').count()==w,f'{N} {c} losanges');chk(pg.is_enabled('.p1')==(c in('Garen','Jinx')),f'{N} {c} se corriger')
            pg.click('[data-t=Jinx]');pg.wait_for_timeout(1500);pg.click('.p1');pg.wait_for_timeout(600);chk(pg.is_enabled('#mGo'),N+' bouton');pg.screenshot(path=f'{OUT}/m-{z}-{g}-2.png');pg.close()
    # se corriger
    pg=page(1920,1080,mk());op(pg);pg.click('[data-t=Garen]');pg.wait_for_timeout(900);pg.click('.p1');pg.click('#mGo');pg.wait_for_timeout(200);r=st(pg);chk('Garen' not in r['fau'] and r['ev']['m']=={'c':'Garen','l':1} and r['ev']['st']==1,'corriger : sauvé tout de suite');pb0=r['pb'];pg.wait_for_selector('#gW',timeout=20000);chk(pg.locator('.band').count()==0,'pas de bandeau');a=st(pg)['active'];pg.click('#gW');pg.wait_for_timeout(700);r=st(pg);chk(r['pb'].get(a,0)==pb0.get(a,0) and r['log'][0].get('sm')=={'c':'Garen','l':1},'pas de +1 pour le champion joué');pg.close()
    # progresser sans palier
    pg=page(1920,1080,mk());op(pg);pg.click('[data-t=Leona]');pg.wait_for_timeout(800);pg.click('.p0');pg.click('#mGo');pg.wait_for_selector('#gW',timeout=20000);r=st(pg);chk(r['pb']['Leona']==mk()['pb']['Leona']+1 and not r.get('evq'),'progresser +1');pg.close()
    # palier avec faute : évolution instable, puis la game
    pg=page(1920,1080,mk());op(pg);pg.click('[data-t=Jinx]');pg.wait_for_timeout(800);pg.click('.p0');pg.click('#mGo');pg.wait_for_selector('#evGo',timeout=40000);chk('instable' in pg.inner_text('.efin').lower(),'instable');pg.click('#evGo');pg.wait_for_selector('#gW',timeout=20000);r=st(pg);chk(r['evp']['Jinx']==3 and r['skin'].get('Jinx') and 'Jinx' not in r['fau'] and not any('evo' in l for l in r['log']),'évolution faite');pg.close()
    # corrigée puis victoire : évolution normale
    pg=page(1920,1080,mk(active='Jinx',fau={}));op(pg);pg.click('[data-t=Jinx]');pg.wait_for_timeout(800);pg.click('.p0');pg.click('#mGo');pg.wait_for_selector('#evGo',timeout=40000);chk('instable' not in pg.inner_text('.efin').lower(),'évolution normale');pg.close()
    # fermeture en plein milieu : effet gardé une seule fois, évolution rejouée
    pg=page(1920,1080,mk());op(pg);pg.click('[data-t=Jinx]');pg.wait_for_timeout(800);pg.click('.p0');pg.click('#mGo');pg.wait_for_timeout(300);v=st(pg)['pb']['Jinx'];pg.reload();pg.wait_for_selector('#evGo',timeout=40000);pg.click('#evGo');pg.wait_for_timeout(900);r=st(pg);chk(r['pb']['Jinx']==v and r['ev']['st']==1 and not r.get('evq'),'reprise');pg.close()
    # fermeture avant le choix : l'écran revient
    pg=page(1920,1080,mk());op(pg);pg.click('[data-t=Jinx]');pg.reload();pg.wait_for_timeout(900);op(pg);chk(st(pg)['ev']['st']==0,'retour avant choix');pg.close()
    # légende grisée
    r=mk();r['pb']['Yasuo']+=2;r['evp']['Yasuo']=7;pg=page(1920,1080,r);op(pg);chk(pg.is_disabled('[data-t=Yasuo]'),'légende grisée');pg.close()
    # tous légendes : jamais de mentor, même forcé
    r=mk();
    for c in EQ: r['pb'][c]=r['pb'].get(c,0)+9
    r['evp']={c:7 for c in EQ};del r['ev'];pg=page(1920,1080,r);pg.evaluate("window.__nzSurp=()=>'mentor';Math.random=()=>.1");pg.locator('.evstep').count() and pg.click('.evstep');pg.wait_for_timeout(600);chk((st(pg).get('ev') or {}).get('s')!='mentor','pas de mentor pour des légendes');pg.close()
    # animations réduites ; surnom long ; un seul champion ; shiny
    r=mk(34,nick={'Jinx':'Bricoleuse infernale'},shiny={'Brand':1});pg=page(1280,720,r,True);op(pg);pg.click('[data-t=Jinx]');pg.wait_for_timeout(200);o=pg.evaluate(OV);chk(not o,f'réduit {o}');pg.click('.p0');pg.click('#mGo');pg.wait_for_selector('#evGo',timeout=20000);pg.close()
    r=mk(7,team=['Jinx'],active='Jinx');pg=page(1920,1080,r);op(pg);pg.click('[data-t=Jinx]');pg.wait_for_timeout(900);chk(not pg.evaluate(OV),'seul');pg.close()
    b.close()
print(f'{n_-len(ko_)}/{n_}');sys.exit(bool(ko_))
