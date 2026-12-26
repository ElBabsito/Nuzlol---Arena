# Départ commun (26/12) : deux lignées au même premier skin = une seule branche à 3 victoires, puis la branche se choisit à 5 (sinon 7), même sans top 1.
# Les lignées d'essai sont posées ici (Braum, Corki, Darius, Heimerdinger de l'atelier au 26/12) : le test ne dépend pas de lignees.json.
import os,sys,re
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'t_evolutions.py'),encoding='utf-8').read().split('with sync_playwright')[0])
sys.path.insert(0,os.path.join(srv.ROOT,'tools'));import lignees as T;import http.server;http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
Z=lambda s,e,n,es=None,**k:{'s':s,'e':e,'n':'Lignée '+n,**({'es':es} if es else {}),**k}
C={'Darius':[Z([2,33,43],'ombre','obscure',[None,None,'ombre']),Z([1,16,14],'feu','du brasier'),Z([1,15,64],'victoire','divine',[None,'victoire','victoire'])],
'Braum':[Z([24,42,-1],'farce','des gourmands'),Z([3,51,-1],'acier','héroïque',[None,'victoire',None]),Z([24,10,-1],'farce','de Noël',[None,'glace',None])],
'Corki':[Z([4,3,6],'feu','des braises'),Z([1,26,-1],'etoiles','de la voie lactée'),Z([5,8,36],'farce','du fun'),Z([5,2,-1],'glace','de l’hiver')],
'Heimerdinger':[Z([3,33,24],'lumiere','de la reconversion pro'),Z([2,5,1],'feu','scientifique'),Z([2,15,6],'feu','du feu',[None,'eau',None])],
'Garen':[Z([1,2,3],'feu','a'),Z([1,2,4],'glace','b')],'Warwick':[Z([1,-1,3],'feu','a'),Z([1,-1,-1],'glace','b')],'Yasuo':[Z([1,2,3],'feu','a'),Z([1,9,3],'feu','b',b={'j':2,'s':10,'e':None})]}
P,_=T.lis();G=T.construit(P,{c:{'l':l} for c,l in C.items()})[0];D=G['Darius']['l']
chk([l.get('c') for l in D]==[None,'feu','feu'] and [l['e'][0] for l in D]==['ombre','feu','victoire'],'Darius : feu, celui du skin');chk([l.get('c') for l in G['Corki']['l']]==[None,None,'farce','farce'],'Corki : farce');chk([l.get('c') for l in G['Braum']['l']]==['farce',None,'farce'] and G['Heimerdinger']['l'][1]['c']=='feu','Braum et Heimerdinger')
chk(T.construit(P,{'Darius':{'l':[dict(l,ec='ombre') if l['s'][0]==1 else l for l in C['Darius']]}})[0]['Darius']['l'][1]['c']=='ombre','élément choisi dans l’atelier')
SKN=json.load(open(os.path.join(srv.ROOT,'skins.json')));KEEP={}
def neuf(b,W,H,**k):
    c,p,er=new(b,W,H,**k);c.route('**/lignees.json',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps(G)));p.reload();p.wait_for_timeout(500);return c,p,er
def suite(p,choisir=0):
    # comme t_evolutions, mais deux choix peuvent se suivre (départ, puis branche) ou ne mener à aucune animation
    vu=[]
    for _ in range(120):
        p.wait_for_timeout(110)
        if p.locator('.ear:not(.pris) .li').count():
            L=[' '.join(x.split()) for x in p.locator('.li b').all_inner_texts()];vu.append(('arbre',len(L),L));p.evaluate("document.querySelector('.ear').dataset.vu=1")
            for _ in range(2):
                if p.locator('.ear[data-vu]:not(.pris)').count():p.locator('.li').nth(min(choisir,len(L)-1)).click()
            try:p.wait_for_function("!document.querySelector('.ear[data-vu]')||document.getElementById('ov').hidden",timeout=9000)
            except Exception:p.screenshot(path=srv.SHOTS+'/bloque.png');chk(False,f'choix bloqué {vu} {json.dumps(st(p),ensure_ascii=False)[:1500]}');return vu
            continue
        if p.locator('#evGo').is_visible():
            vu.append(('anim',p.evaluate("document.querySelector('.efin').className.split(' ')[1]"),p.inner_text('.efin')));p.click('#evGo');p.wait_for_timeout(120);continue
        if p.is_hidden('#ov') and not st(p).get('evq'):
            p.wait_for_timeout(330)
            if p.is_hidden('#ov'):return vu
    chk(False,f'suite bloquée {vu}');return vu
GEO="()=>{const W=innerWidth,H=innerHeight;return [...document.querySelectorAll('.li,.li b,.li b u,.ear h2,.ra')].filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.top<-1||r.right>W+1||r.bottom>H+1}).map(e=>e.className+e.textContent).concat([...document.querySelectorAll('.li')].flatMap(l=>{const q=l.getBoundingClientRect();return [...l.querySelectorAll('u,i')].filter(e=>{const r=e.getBoundingClientRect();return r.left<q.left+4||r.right>q.right-4||r.bottom>q.bottom-8}).map(e=>'déborde '+e.textContent)}))}"
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    c,p,er=neuf(b,1440,900)
    REP=lambda q,**k:{**{a:v for a,v in q.items() if a not in('fz','ko','ot','idle','fau','ux','offer','ev')},**k}
    def cas(run,ch,res='W',k=0):put(p,run);note(p,ch,res);return suite(p,k),st(p)
    M=lambda ch,w,**k:mk({ch:w,'Lux':1},**k)
    v,r=cas(M('Darius',2),'Darius','T',1);chk(v[0][1]==2 and v[0][2]==['Lignée obscure','Lignée du brasier ou divine'],f'3 victoires au choix : 2 branches {v}');chk(r['skin']['Darius']==1 and len(r['lin']['Darius']['d'])==2,'départ commun gardé avec ses 2 suites')
    for k,(sk,n) in enumerate(((16,'du brasier'),(15,'divine'))):
        r5=REP(r,pb={'Darius':1});put(p,r5);note(p,'Darius','W');v=suite(p,k);q=st(p)
        chk([x[0] for x in v]==['arbre','anim'] and v[0][2]==['Lignée du brasier','Lignée divine'] and q['skin']['Darius']==sk and 'd' not in q['lin']['Darius'] and q['lin']['Darius']['n']=='Lignée '+n,f'5 victoires sans top 1 : choix de la branche {n} {v}')
        v,q=cas(REP(q,pb={'Darius':2}),'Darius');chk([x[0] for x in v]==['anim'] and v[0][1]=='leg' and q['skin']['Darius']==(14,64)[k],f'7 victoires : pas redemandé {v}')
    n=[0,0]
    for _ in range(40):v,q=cas(M('Darius',2),'Darius');n[q['skin']['Darius']-1]+=1;chk(len(v)==1,'hasard : pas d’écran')
    chk(min(n)>=9,f'une chance sur deux {n}')
    v,q=cas(M('Braum',2),'Braum','T');chk(v[0][2]==['Lignée des gourmands ou de Noël','Lignée héroïque'],f'Braum : même départ regroupé {v[0]}')
    v,q=cas(M('Corki',2),'Corki','T',2);chk(v[0][1]==3 and q['skin']['Corki']==5,f'Corki {v[0]}');v,q=cas(M('Heimerdinger',2),'Heimerdinger','T',1);chk(v[0][1]==2,f'Heimerdinger {v[0]}')
    # faute : instable après le choix ; même suite à 5 : choix repoussé à 7 ; aucune suite ; 2e choix dans une branche ; rechargement ; ancien run
    v,q=cas(M('Darius',4,lin=r['lin'],evp={'Darius':3},skin={'Darius':1},fau={'Darius':'s'}),'Darius','W',1);chk(v[1][1]=='ins' and q['skin']['Darius']==15,f'instable après le choix {v}')
    v,q=cas(M('Garen',2),'Garen');chk('d' in q['lin']['Garen'],'Garen commun');v,q=cas(REP(q,pb={'Garen':1}),'Garen');chk([x[0] for x in v]==['anim'] and q['skin']['Garen']==2 and 'd' in q['lin']['Garen'],f'même skin à 5 : pas de question {v}')
    v,q=cas(REP(q,pb={'Garen':2}),'Garen','W',1);chk([x[0] for x in v]==['arbre','anim'] and v[1][1]=='leg' and q['skin']['Garen']==4,f'choix à 7 {v}')
    v,q=cas(M('Warwick',2),'Warwick');v,q=cas(REP(q,pb={'Warwick':1}),'Warwick');chk(not v and 'd' in q['lin']['Warwick'],f'aucune évolution à 5 {v}');v,q=cas(REP(q,pb={'Warwick':2}),'Warwick','W',1);chk(v and v[0][0]=='arbre' and q['skin']['Warwick']==1,f'branche sans suite choisie {v}')
    v,q=cas(M('Yasuo',2),'Yasuo');v,q=cas(REP(q,pb={'Yasuo':1}),'Yasuo','W',1);chk(q['skin']['Yasuo']==9 and q['lin']['Yasuo'].get('b'),f'branche avec un 2e choix {v}');v,q=cas(REP(q,pb={'Yasuo':2}),'Yasuo','W',1);chk(v[0][0]=='arbre' and q['skin']['Yasuo']==10,f'2e choix ensuite {v}')
    put(p,M('Darius',4,lin=r['lin'],evp={'Darius':3},skin={'Darius':1}));note(p,'Darius');p.wait_for_selector('.li');p.reload();p.wait_for_timeout(700);v=suite(p,1);chk(v and v[0][1]==2 and st(p)['skin']['Darius']==15,f'rechargé pendant le choix {v}')
    v,q=cas(M('Darius',6,evo0={'Darius':1}),'Darius','T',1);chk(q['skin']['Darius']==64 and [x[0] for x in v]==['arbre','arbre','anim'],f'ancien run à 7 : départ puis branche {v}')
    v,q=cas(M('Darius',2,shiny={'Darius':1}),'Darius','W',1);chk(v[1][1]=='shy' and 'd' in q['lin']['Darius'],f'shiny {v}')
    # voyageur : rang Vétéran = départ commun gardé, Héros et Légende = branche déjà prise
    c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=open(srv.ROOT+'/index.html',encoding='utf-8').read().replace("if(S.run&&S.run.rez){delete S.run.rez;save()}","if(S.run&&S.run.rez){delete S.run.rez;save()}\nwindow.__E=s=>eval(s);")));put(p,mk({'Lux':5,'Jinx':1}))
    z=p.evaluate("""async()=>{const L=await window.__E('loadLin()'),o=[];window.__L=L;for(let i=0;i<3000;i++){const e={};window.__e=e;window.__E("voyOffers(S.run,window.__e,window.__L)");for(const c of['Darius','Braum','Corki'])if(e.vr[c]&&e.vr[c].k>=2)o.push([c,e.vr[c].k,!!e.vr[c].l.d,e.vr[c].s])}return o}""")
    chk(len(z)>30 and all(not x[2] or x[1]==2 for x in z) and any(x[2] for x in z) and all(x[3]==1 or not x[2] for x in z if x[0]=='Darius'),f'voyageur ({len(z)}) {[x for x in z if x[2] and x[1]!=2][:3]}')
    chk(not er,f'erreurs {er[:3]}');c.close()
    for W,H in ((1280,720),(1920,1080),(2560,1440),(1280,577)):
        c,p,er=neuf(b,W,H,rm=False)
        for ch,w,k in (('Darius',2,1),('Heimerdinger',2,1),('Braum',2,0),('Corki',2,2),('Darius',4,1)):
            put(p,M(ch,w,**(dict(lin=r['lin'],evp={'Darius':3},skin={'Darius':1}) if w==4 else {})));note(p,ch,'W' if w==4 else 'T');p.wait_for_selector('.li');p.wait_for_timeout(900);g=p.evaluate(GEO);chk(not g,f'{W}x{H} {ch} {g}')
            chk(p.locator('.fk').count()==(0 if w==4 else 1),f'{W} {ch} fourche');p.screenshot(path=f'{srv.SHOTS}/commun_{ch}{w}_{W}x{H}.png');p.locator('.li').nth(k).hover();p.wait_for_timeout(700);g=p.evaluate(GEO);chk(not g,f'{W}x{H} {ch} survol {g}');p.screenshot(path=f'{srv.SHOTS}/commun_{ch}{w}_{W}x{H}_survol.png')
        chk(not er,f'{W} {er[:2]}');c.close()
    b.close()
print(f't_commun : {ok}/{ok+fail}');raise SystemExit(fail>0)
