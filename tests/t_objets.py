# Or, sac, objets, glisser-déposer, marchand, pactes, défi facile, conversion des anciennes runs (01/01/2027) ; PC et téléphone en paysage
import json,sys,srv
from playwright.sync_api import sync_playwright
srv.serve();ok=fail=0;SH='shots' in sys.argv
def chk(c,m):
    global ok,fail
    if c: ok+=1
    else: fail+=1;print('ÉCHEC :',m,flush=True)
T=['Garen','Jinx','Leona','Brand']
ALL='choc1 choc2 choc3 cad1 cad2 cad3 ent1 ent2 ent3 fil tente piment boussole'.split()
def mk(w=6,**k):
    r={'n':1,'start':'x','f2':1,'ev2':1,'or':5,'obj':{},'team':T,'dead':[],'active':'Garen','wins':w,'losses':0,'caps':w//3,'camps':[10,20,30,40],'log':[{'c':T[i%4],'r':'V','t':'x','h':w-i} for i in range(w)],'build':{c:'AP' for c in T},'rerolls':1,'top1':0,'bon':{'bouclier':1},'pb':{},'skin':{},'fz':{},'ot':{},'ko':{},'idle':{},'fil':{}}
    r.update(k);return r
M="if(S.run&&S.run.rez){delete S.run.rez;save()}";HTML=open(srv.ROOT+'/index.html').read();assert M in HTML;HTML=HTML.replace(M,M+'\nwindow.__E=s=>eval(s);')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for W,H,ph in ((1600,900,0),(1366,768,0),(873,393,1)):
        t=f'{W}x{H}';c=b.new_context(service_workers='block',viewport={'width':W,'height':H},**(dict(device_scale_factor=2,is_mobile=True,has_touch=True) if ph else {}));srv.routes(c,ev=True,ph=bool(ph))
        c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();er=[];pg.on('pageerror',lambda e:er.append(str(e)));pg.goto('http://127.0.0.1:8765/index.html');pg.wait_for_timeout(600)
        fr=lambda:next((f for f in pg.frames if f.query_selector('#sac')),pg.main_frame)
        S=lambda:json.loads(pg.evaluate("localStorage.getItem('nuzlocke-arena-v2')"))['run']
        def put(r):
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload()
            for _ in range(60):
                pg.wait_for_timeout(200)
                if any(f.query_selector('#sac') for f in pg.frames): break
            pg.wait_for_timeout(700);return fr()
        def shot(n):
            if SH: pg.screenshot(path=f'{srv.SHOTS}/obj-{n}-{W}.jpg',type='jpeg',quality=90)
        def bag(r):
            F=put(r);F.click('#sac');F.wait_for_selector('.zk .zkH');F.wait_for_timeout(900);return F
        def ctr(F,s):
            z=F.locator(s).first.bounding_box();return z['x']+z['width']/2,z['y']+z['height']/2
        def joue(F,pl):
            F.click('#cur');F.wait_for_selector('.arn');F.wait_for_timeout(500)
            if F.query_selector('.tst'):
                F.click({1:'#gT',2:'#gW',5:'#gL'}[pl]);F.wait_for_timeout(300);d=F.query_selector('.tst .defeat');d and d.click();return F.wait_for_timeout(1500)
            F.click('#gE');F.wait_for_selector('.arn.p2',timeout=20000);F.wait_for_timeout(900);F.click(f'.st[data-p="{pl}"]');F.wait_for_timeout(500);F.click('#gV')
            for _ in range(60):
                F.wait_for_timeout(500)
                if F.query_selector('#adOk'): F.click('#adOk')
                if F.is_hidden('#ov') or F.query_selector('.plq .row2 button'): break
            F.wait_for_timeout(800)
        O=lambda k:f'.zkI[data-k="{k}"]'
        C=lambda c:f'.zkH[data-h="{c}"] .pnw'
        def drag(F,k,to,drop=True,mid=None):
            x,y=ctr(F,O(k));X,Y=ctr(F,to) if isinstance(to,str) else to
            if ph:
                # vrai doigt : par le protocole du navigateur
                cd=c.new_cdp_session(pg);e=lambda n,*a:cd.send('Input.dispatchTouchEvent',{'type':n,'touchPoints':[{'x':a[0],'y':a[1]}] if a else []})
                e('touchStart',x,y)
                for i in range(1,11): e('touchMove',x+(X-x)*i/10,y+(Y-y)*i/10);pg.wait_for_timeout(16)
                if mid: mid()
                e('touchEnd')
            else:
                pg.mouse.move(x,y);pg.mouse.down()
                for i in range(1,11): pg.mouse.move(x+(X-x)*i/10,y+(Y-y)*i/10);pg.wait_for_timeout(16)
                if mid: mid()
                pg.mouse.up()
            pg.wait_for_timeout(320)
        fin=lambda F,ms=2600:F.wait_for_timeout(ms)
        # --- glisser-déposer
        R=dict(obj={k:2 for k in ALL},fz={'Brand':2,'Jinx':1},idle={'Leona':8,'Garen':3},ux={'Garen':{'0':['b',0,'feu',3]}})
        F=bag(mk(**R));shot('sac')
        drag(F,'choc1',C('Brand'),mid=lambda:(chk(F.locator('.zkV.main').count()==1 and F.locator('.zkH.sur').count()==1,f'{t} objet sous le curseur, carte éclairée'),shot('glisse')))
        chk(S()['fz'].get('Brand')==2,f'{t} rien d’appliqué avant confirmation');chk(F.locator('.zkH[data-h=Brand] #zkU').count()==1 and F.locator('.zkH[data-h=Brand] .zkp').count()==1,f'{t} objet posé et bouton sur la carte');shot('pose')
        F.click('#zkU');fin(F);s=S();chk(s['fz'].get('Brand')==1 and s['obj']['choc1']==1,f'{t} chocolat utilisé {s["fz"]}');chk(F.locator('.zkp').count()==0,f'{t} plus d’objet posé')
        drag(F,'choc1',C('Garen'));F.wait_for_timeout(700);chk(F.locator('#zkU').count()==0 and F.locator('.zkV').count()==0 and F.locator('.zkI.on').count()==0 and S()['obj']['choc1']==1,f'{t} champion pas concerné : annulé {F.locator("#zkU").count()} {F.locator(".zkV").count()} {F.locator(".zkI.on").count()} {S()["obj"]}')
        drag(F,'cad2',(W*.5,H*.04));chk(F.locator('#zkU').count()==0 and S()['obj']['cad2']==2,f'{t} lâché à côté : annulé')
        drag(F,'cad1',C('Leona'));F.click(C('Leona'));F.wait_for_timeout(200);chk(F.locator('.zkp').count()==0 and F.locator('#zkU').count()==0 and S()['idle']['Leona']==8,f'{t} reclic sur la carte : annulé')
        drag(F,'choc3',C('Garen'));chk(F.locator('.zkH.on').count()==2 and F.locator('.zkH[data-h=Garen] #zkU').count()==1,f'{t} objet d’équipe : tous les concernés éclairés');shot('equipe');F.click('#zkU');fin(F,3000);s=S();chk(not s['fz'] and s['obj']['choc3']==1,f'{t} fontaine {s["fz"]}')
        # cliquer marche encore
        F.click(O('cad1'));F.click(C('Leona'));F.wait_for_timeout(400);F.click('#zkU');fin(F);chk(S()['idle']['Leona']==4,f'{t} petit cadeau au clic');F.click(C('Leona'))
        F.click(O('cad3'));F.wait_for_timeout(250);F.click('#zkU');fin(F,3000);chk(not any(S()['idle'].get(x) for x in T),f'{t} cadeaux pour tous')
        drag(F,'fil',C('Garen'));F.click('#zkU');fin(F);chk(not (S().get('ux') or {}).get('Garen'),f'{t} fil d’or : évolution réparée')
        drag(F,'piment',C('Jinx'));F.click('#zkU');fin(F);s=S();chk(s['fz'].get('Jinx')==2 and s['pim']=={'Jinx':1} and F.locator('.pnpi').count()==1,f'{t} piment {s["fz"]} {s.get("pim")} {F.locator(".pnpi").count()}');shot('piment')
        pb=s['pb'].get('Brand',0);drag(F,'ent1',C('Brand'));F.click('#zkU');fin(F);chk(S()['pb'].get('Brand',0)==pb+1,f'{t} entraînement')
        F.keyboard.press('Escape') if False else F.click('#zkQ');F.wait_for_timeout(500);chk(F.is_hidden('#ov'),f'{t} sac fermé')
        # piment : la victoire suivante compte double
        s=S();s['fz']={};s['active']='Jinx';s['ev']={'g':7,'k':'surp','st':1,'s':None};F=put(s);w0=s['pb'].get('Jinx',0);joue(F,2);s=S();chk(s['pb'].get('Jinx',0)==w0+1 and not (s.get('pim') or {}).get('Jinx'),f'{t} piment : victoire double {s["pb"]} {s.get("pim")}');chk(s['or']==7 and s['log'][0].get('or')==2,f'{t} 2e place : 2 pièces ({s["or"]})')
        F.wait_for_timeout(1500);chk(F.inner_text('#orb').strip()=='7',f'{t} or affiché {F.inner_text("#orb")}');shot('montagne')
        # --- boussole et tente
        F=bag(mk(obj={'boussole':1,'tente':1}));F.click(O('boussole'));F.wait_for_timeout(250);F.click('#zkU');F.wait_for_timeout(1700);s=S();chk(s.get('bou') and s['bou']['g']==7 and s['bou']['k']!='surp' and 'boussole' not in s['obj'],f'{t} boussole {s.get("bou")}');chk(F.is_hidden('#ov'),f'{t} retour montagne');shot('boussole')
        F=bag(mk(obj={'tente':1}));F.click(O('tente'));F.wait_for_timeout(250);chk(F.is_disabled('#zkU'),f'{t} tente inutile sans réserve')
        F=bag(mk(obj={'tente':1},reserve=['Ashe']));F.click(O('tente'));F.wait_for_timeout(250);F.click('#zkU');F.wait_for_selector('.cscr',timeout=15000);F.wait_for_timeout(1500);chk(S()['tente']==1 and not S()['obj'],f'{t} tente : camp ouvert');shot('tente')
        F=put(S());F.wait_for_selector('.cscr',timeout=15000);chk(True,'');F.wait_for_timeout(800);F.click('#campGo');F.wait_for_timeout(4000);chk(F.is_hidden('#ov') and not S().get('tente') and S()['camps']==[10,20,30,40],f'{t} tente : camp quitté, camps de base intacts')
        # --- clavier, sac vide, dette
        F=bag(mk(obj={},bon={'bouclier':-1},rerolls=0));chk('vide' in F.inner_text('.zkF'),f'{t} sac vide');F.click('.zkI[data-k=bouclier]');F.wait_for_timeout(250);chk('dois' in F.inner_text('.zkD'),f'{t} dette dite');F.click('#zkQ');F.wait_for_timeout(400)
        # --- marchand, pacte, défi
        F=put(mk(or_=1,ev={'g':7,'k':'surp','st':0,'s':'marchand','sh':['choc1','ent1','fil','tente','choc3'],'v':[]}));F.wait_for_timeout(600)
        def rencontre(r,sel):
            F=put(r);F.evaluate("()=>{const e=document.querySelector('.evm.evstep')||document.querySelector('#cur');e.click()}");F.wait_for_selector(sel,timeout=15000);F.wait_for_timeout(1500);return F
        F=rencontre(mk(ev={'g':7,'k':'surp','st':0,'s':'marchand','sh':['choc1','ent1','fil','tente','choc3'],'v':[]}),'.mk');shot('marchand');F.click('.mkO[data-i="0"]');F.wait_for_timeout(300);F.click('#mkA');F.wait_for_timeout(2600);s=S();chk(s['or']==3 and s['obj'].get('choc1')==1 and s['ev']['v']==[0],f'{t} achat {s["or"]} {s["obj"]}');F.click('.mkO[data-i="2"]');F.wait_for_timeout(200);chk(F.is_disabled('#mkA'),f'{t} trop cher')
        F.click('#mkP');F.wait_for_timeout(3500);s=S();chk(s['ev']['st']==1 and not F.query_selector('.mk'),f'{t} marchand quitté')
        F=rencontre(mk(7,ev={'g':8,'k':'pact','st':0,'o':[{'k':'ent3','p':'maigre'},{'k':'choc1','p':'dette'},{'k':'grace','p':'fatigue'}]}),'#pOk');shot('pacte');chk(F.locator('[aria-label],.pf,.pcO').count()>0 and 'Promotion' in F.inner_text('#ovBody'),f'{t} pacte avec objets')
        # bandeau de l'arène après un pacte d'objet, puis défi facile
        F=put(mk(7,ev={'g':8,'k':'pact','st':1,'o':[],'x':{'k':'ent3','p':'maigre'}}));F.click('#cur');F.wait_for_selector('.arn .arb');F.wait_for_timeout(400);chk('Promotion contre' in F.inner_text('.arb'),f'{t} bandeau du pacte');F.evaluate("1")
        F=put(mk(10,ev={'g':11,'k':'defi','st':1,'d':{'id':'moins','c':'Garen','ob':'choc1'}}));F.click('#cur');F.wait_for_selector('.arn .arb');F.wait_for_timeout(600);chk(F.locator('.arb .arm .eimg').count()==2,f'{t} bandeau du défi');shot('bandeau')
        F=rencontre(mk(10,camps=[10],ev={'g':11,'k':'defi','st':0,'o':[{'id':'moins','c':'Garen','ob':'choc1'},{'id':'build','b':'AP'}]}),'.rcD');shot('defi')
        # défi facile gagné : l'objet arrive dans le sac
        F=put(mk(10,camps=[10],ev={'g':11,'k':'defi','st':1,'d':{'id':'moins','c':'Garen','ob':'cad1'}}));joue(F,1);F.wait_for_selector('.plq .row2 button');F.wait_for_timeout(600);shot('gains');s=S();chk(s['obj'].get('cad1')==1 and s['or']==8 and s['rerolls']==2,f'{t} défi facile : objet {s["obj"]} {s["or"]} {s["rerolls"]}');x=F.inner_text('.plq').lower();chk('petit cadeau' in x and 'pièces' in x,f'{t} fenêtre {x!r}')
        F=put(mk(10,camps=[10],ev={'g':11,'k':'defi','st':1,'d':{'id':'moins','c':'Garen','ob':'cad1'}}));joue(F,5);s=S();chk(s['rerolls']==0 and not s['obj'] and s['or']==5,f'{t} défi facile perdu {s["rerolls"]} {s["obj"]}')
        # --- tirage : pactes et étal
        F=put(mk());z=F.evaluate("window.__E(`(()=>{const r=S.run,o=[];for(let i=0;i<300;i++){const a=pactOffers(r);o.push([a.length,a.filter(x=>OBJ[x.k]).length,new Set(a.map(x=>x.k)).size,a.some(x=>HORS.includes(x.k)||x.k==='recon'),etal().map(k=>OBT[k]).join(''),new Set(etal()).size])}return o})()`)")
        chk(all(a==3 and n==2 and u==3 and not h and e=='CCRRE' and v==5 for a,n,u,h,e,v in z),f'{t} tirages {[x for x in z if x[0]!=3 or x[1]!=2][:2]}')
        # --- ancienne run
        r=mk(bon={'recon':2,'grace':1});[r.pop(k) for k in ('or','obj')];F=put(r);s=S();chk(s['or']==5 and s['obj'].get('cad2')==2 and 'recon' not in s['bon'],f'{t} conversion {s["or"]} {s["obj"]}')
        chk(not er,f'{t} erreurs {er[:3]}');c.close()
    b.close()
print(f't_objets : {ok} OK, {fail} échec(s)');raise SystemExit(fail>0)
