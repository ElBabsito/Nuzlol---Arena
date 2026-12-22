# Sons et ambiance (sous-tâche 8) : bons sons aux bons moments, file des jingles, ambiance/vent/feu, Options (curseurs seuls B), hors connexion
import json,os
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS,ROOT
serve()
URL='http://127.0.0.1:8765/index.html'
fails=[];n=[0]
def chk(c,msg):
    n[0]+=1
    if not c:fails.append(msg)
OK='nuzlocke-arena-opts';SK='nuzlocke-arena-v2'
TEAM=['Ahri','MasterYi','Nunu','Thresh','KSante']
B={'Ahri':'AP','MasterYi':'On-hit','Nunu':'Enclume','Thresh':'Tank','KSante':'Tank','Zed':'Létalité','Jinx':'Tireur','Garen':'Bruiser'}
def run(wins,team=None,reserve=None,dead=None,caps=None,camps=None,extra_losses=0):
    # wins : liste de champions gagnants dans l'ordre ; le premier est la game 1
    team=team or list(TEAM);log=[];g=0
    for c in wins:g+=1;log.insert(0,{'c':c,'r':'V','t':'x','h':g})
    for i in range(extra_losses):g+=1;log.insert(0,{'c':'Zed','r':'D','t':'x','h':g})
    G=len(wins)+extra_losses
    return {'start':'x','team':team,'dead':dead if dead is not None else ([{'c':'Zed','t':'x'}] if extra_losses else []),'active':team[0] if team else None,'wins':len(wins),'losses':extra_losses,
            'caps':G//3 if caps is None else caps,'log':log,'reserve':reserve or [],'camps':camps if camps is not None else [x for x in (10,20,30,40) if x<=G],'build':dict(B)}
def put(pg,r,opts=None):
    pg.evaluate("([r,o])=>{localStorage.setItem('%s',JSON.stringify({run:r}));if(o)localStorage.setItem('%s',JSON.stringify(o))}"%(SK,OK),[r,opts])
    pg.reload();pg.wait_for_timeout(400)
def log(pg):return pg.evaluate("window.__nzSnd.slice()")
def clr(pg):pg.evaluate("window.__nzSnd.length=0")
def names(pg):return [x[0] for x in log(pg)]
def ready(pg):pg.wait_for_function("()=>window.__nzAC!==undefined||true");pg.wait_for_timeout(700)
def unlock(pg):pg.mouse.click(5,5);pg.wait_for_timeout(500)
def w(pg,ms=250):pg.wait_for_timeout(ms)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    def ctx_new(vp=(390,844),opts=True):
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},has_touch=True,device_scale_factor=2);routes(c)
        c.add_init_script("window.__nzSnd=[];")
        if opts:c.add_init_script("if(!sessionStorage.getItem('o')){localStorage.setItem('%s','{\"sfx\":true,\"vib\":false}');sessionStorage.setItem('o','1')}"%OK)
        return c
    ctx=ctx_new();pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text));pg.set_default_timeout(5000)
    pg.goto(URL);w(pg,1200)
    # 1) migration des anciennes options + rien avant le premier toucher
    o=pg.evaluate("JSON.parse(localStorage.getItem('%s'))"%OK)
    chk(names(pg)==[],'aucun son avant le premier toucher : %s'%names(pg))
    # 2) premier toucher : l'ambiance démarre ; démarrage d'un run
    pg.click('#start');w(pg,600)
    chk('amb' in names(pg),'ambiance lancée au premier toucher : %s'%names(pg))
    chk(pg.evaluate("window.__nzAC.state")=='running','contexte audio actif')
    clr(pg);pg.locator('.cw').first.click();w(pg);chk(names(pg)==['card'],'carte du starter : %s'%names(pg))
    clr(pg);pg.click('#pkOk');w(pg,500);chk(names(pg)==[],'1er starter validé, sans son de départ : %s'%names(pg))
    clr(pg);pg.locator('.cw').nth(1).click();w(pg);chk(names(pg)==['card'],'carte du 2e starter : %s'%names(pg))
    clr(pg);pg.click('#pkOk');w(pg,500);chk(names(pg)==[],'2e starter validé, sans son de départ : %s'%names(pg))
    clr(pg);pg.click('#duoGo');w(pg);chk(names(pg)==['start'],'début de run (Commencer l\'ascension) : %s'%names(pg))
    o=pg.evaluate("JSON.parse(localStorage.getItem('%s')||'{}')"%OK)
    # 3) une game : toucher, victoire
    clr(pg);pg.click('#cur');w(pg);chk(names(pg)==['tap'],'toucher Game 1 : %s'%names(pg))
    clr(pg);pg.click('#gW');w(pg);chk(names(pg)==['win'],'victoire : %s'%names(pg))
    # 4) top 1 : jingle top, écran bonus silencieux
    clr(pg);pg.click('#cur');w(pg);pg.click('#gT');w(pg,600);chk(names(pg)==['tap','top'],'top 1 : %s'%names(pg))
    clr(pg);pg.click('#bOk');w(pg,700)
    # game 3 = capture : ouverture automatique silencieuse sauf la carte
    clr(pg);pg.click('#cur');w(pg);pg.click('#gW');w(pg,900)
    chk(pg.locator('#cpOk').count()==1,'capture ouverte après la game 3')
    chk(names(pg)==['tap','win','palier'],'game 3 : 3e victoire du starter = palier, capture ouverte sans clic parasite : %s'%names(pg))
    clr(pg);pg.click('#cpRe');w(pg,500);chk(names(pg)==['reroll'],'relancer les 3 : %s'%names(pg))
    clr(pg);pg.locator('.cw').nth(1).click();w(pg);pg.click('#cpOk');w(pg,500);chk(names(pg)==['card','cap'],'capture : %s'%names(pg))
    pg.click('#ovBody .row2 button');w(pg,400)
    # 5) défaite : confirmation puis jingle
    clr(pg);pg.click('#cur');w(pg)
    if pg.locator('#ovBody .pk:not(.ko)').count():pg.locator('#ovBody .pk:not(.ko)').first.click();w(pg)
    pg.click('#gL');w(pg);chk('lose' not in names(pg),'pas de jingle avant confirmation')
    clr(pg);pg.click('#ovBody button.defeat');w(pg,500);chk(names(pg)==['lose'],'défaite : %s'%names(pg))
    pg.screenshot(path=SHOTS+'/s_montagne.png')
    # 6) file des jingles : victoire + palier (3e victoire du même champion), écart de temps
    put(pg,run(['Ahri','Ahri','MasterYi','Nunu'],caps=1));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk[data-c=Ahri]').click();w(pg);pg.click('#gW');w(pg,600)
    L=log(pg);nm=[x[0] for x in L];chk(nm==['tap','tap','win','palier'],'victoire + palier 3 : %s'%nm)
    if len(L)==4:chk(L[3][1]>=L[2][1]+0.5,'palier joué après la fin de la victoire : %s'%L)
    # palier 5 et légende 7 (top 1)
    put(pg,run(['Ahri']*4+['Nunu']*2,caps=2));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk[data-c=Ahri]').click();w(pg);pg.click('#gW');w(pg,600);chk(names(pg)[-2:]==['win','palier'],'palier 5 : %s'%names(pg))
    put(pg,run(['Ahri']*6+['Nunu']*1,caps=2));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk[data-c=Ahri]').click();w(pg);pg.click('#gT');w(pg,600);chk(names(pg)[-2:]==['top','top'],'légende 7 au top 1 (top puis légende) : %s'%names(pg))
    pg.click('#bOk');w(pg,300)
    # victoire n°8 : pas de palier
    put(pg,run(['Ahri']*7+['Nunu']*1,caps=2));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk[data-c=Ahri]').click();w(pg);pg.click('#gW');w(pg,600);chk(names(pg)==['tap','tap','win'],'8e victoire sans palier : %s'%names(pg))
    # 7) camp de base : annonce P01 puis feu, échange = pas, reprendre = feu éteint, pas de jingle à l'intérieur
    put(pg,run(['Ahri','MasterYi','Nunu','Thresh','KSante','Ahri','MasterYi','Nunu','Thresh'],reserve=['Jinx'],caps=3,camps=[]));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk[data-c=KSante]').click();w(pg);pg.click('#gW');w(pg,1500)
    chk(pg.locator('#campGo').count()==1,'camp ouvert après la game 10')
    nm=names(pg);chk(nm[:4]==['tap','tap','win','camp'] and 'feu' in nm,'annonce du camp puis feu : %s'%nm)
    L=log(pg);fe=[x for x in L if x[0]=='feu'];cp=[x for x in L if x[0]=='camp']
    if fe and cp:chk(fe[0][1]>=cp[0][1],'feu après le début du jingle du camp')
    clr(pg);pg.locator('.cm[data-z=r]').first.click();w(pg);pg.locator('.cm[data-z=t]').first.click();w(pg,400)
    chk(names(pg)==['tap','swap'],'échange au camp : %s'%names(pg))
    chk('camp' not in names(pg),'pas de jingle dans le camp')
    pg.screenshot(path=SHOTS+'/s_camp.png')
    clr(pg);pg.click('#campGo');w(pg,500);chk(names(pg)==['-feu','tap'] or sorted(names(pg))==['-feu','tap'],'reprendre l\'ascension : %s'%names(pg))
    # camp rechargé : feu relancé sans jingle tant qu'aucun toucher ; après toucher, feu
    put(pg,run(['Ahri','MasterYi','Nunu','Thresh','KSante','Ahri','MasterYi','Nunu','Thresh','KSante'],reserve=['Jinx'],caps=3,camps=[]));w(pg,500)
    chk(pg.locator('#campGo').count()==1,'camp rouvert au rechargement')
    chk(names(pg)==[],'rien avant toucher (rechargement au camp) : %s'%names(pg))
    pg.mouse.click(5,5);w(pg,600);nm=names(pg);chk('feu' in nm and 'amb' in nm and 'camp' not in nm,'au premier toucher : ambiance + feu, pas d\'annonce : %s'%nm)
    pg.click('#campGo');w(pg,300)
    # 8) Équipe, fiche, skin, build, surnom
    put(pg,run(['Ahri']*5+['Nunu'],caps=2));unlock(pg)
    clr(pg);pg.click('.fb[data-p=team]');w(pg);chk(names(pg)==['team'],'ouvrir l\'Équipe : %s'%names(pg))
    clr(pg);pg.locator('.tlist .cw[data-c=Ahri]').click();w(pg);chk(names(pg)==['team'],'ouvrir une fiche : %s'%names(pg))
    clr(pg);pg.click('#fBack');w(pg);chk(names(pg)==['team'],'retour fiche → Équipe (un seul son) : %s'%names(pg))
    pg.locator('.tlist .cw[data-c=Ahri]').click();w(pg)
    clr(pg);pg.click('.frow[data-k=build]');w(pg);pg.locator('.brw:not(.now)').first.click();w(pg);pg.click('#bOk');w(pg,400)
    chk(names(pg)==['tap','tap','forge'],'changement de build : %s'%names(pg))
    clr(pg);pg.click('#fName');w(pg);pg.fill('#nkIn','Renarde');pg.click('#nkOk');w(pg);chk(names(pg)==['tap','nick'],'surnom : %s'%names(pg))
    clr(pg);pg.click('.frow[data-k=skin]');pg.wait_for_selector('.st',timeout=8000);w(pg);pg.locator('.st').nth(1).click();w(pg);pg.click('#sOk');w(pg,400)
    chk(names(pg)==['tap','tap','skin'],'porter un skin : %s'%names(pg))
    pg.click('#fClose');w(pg)
    # 9) Journal : ouvrir, onglet, fermer (croix et fond)
    clr(pg);pg.click('.fb[data-p=journal]');w(pg);chk(names(pg)==['jopen'],'Journal ouvert : %s'%names(pg))
    clr(pg);pg.locator('[role=tab][data-t=grave]').click();w(pg);chk(names(pg)==['jtab'],'onglet : %s'%names(pg))
    clr(pg);pg.locator('[role=tab][data-t=grave]').click();w(pg);chk(names(pg)==[],'onglet déjà actif : silence')
    clr(pg);pg.click('#ovBody .close');w(pg);chk(names(pg)==['jclose'],'Journal fermé (croix) : %s'%names(pg))
    pg.click('.fb[data-p=journal]');w(pg);clr(pg);pg.mouse.click(195,40);w(pg);chk(names(pg)==['jclose'] and pg.is_hidden('#ov'),'Journal fermé (fond) : %s'%names(pg))
    clr(pg);pg.click('.fb[data-p=team]');w(pg);pg.click('#ovBody .close');w(pg);chk('jclose' not in names(pg),'fermer l\'Équipe : pas de livre')
    # 10) Options B : curseurs seuls
    clr(pg);pg.click('.fb[data-p=opts]');w(pg);chk(names(pg)==['tap'],'ouvrir Options : %s'%names(pg))
    chk(pg.locator('input[type=range]').count()==2 and pg.locator('.ico').count()==2 and pg.locator('.sw').count()==1,'Options : 2 curseurs, 2 haut-parleurs, 1 interrupteur')
    chk('bientôt' not in pg.inner_text('#ovBody').lower(),'plus de « bientôt »')
    v=pg.evaluate("[...document.querySelectorAll('#ovBody input[type=range]')].map(r=>r.value)");chk(v==['80','50'],'valeurs par défaut : %s'%v)
    outs=pg.evaluate("[...document.querySelectorAll('#ovBody .vol output')].map(o=>o.textContent)");chk(outs==['80 %','50 %'],'affichage : %s'%outs)
    pg.screenshot(path=SHOTS+'/s_options.png')
    sw_=pg.evaluate("document.querySelector('.sheet').scrollWidth<=document.querySelector('.sheet').clientWidth");chk(sw_,'Options sans débordement')
    # couper l'ambiance
    clr(pg);pg.click('.ico[data-m=amb]');w(pg,300);nm=names(pg);chk('-amb' in nm and 'tap' in nm,'couper l\'ambiance : %s'%nm)
    chk(pg.inner_text('.vol:nth-of-type(1) output') if False else pg.evaluate("document.querySelectorAll('#ovBody .vol output')[1].textContent")=='coupé','affichage coupé')
    chk(pg.evaluate("document.querySelector('.ico[data-m=amb]').getAttribute('aria-pressed')")=='false','haut-parleur barré')
    clr(pg);pg.click('.ico[data-m=amb]');w(pg,300);chk('amb' in names(pg),'remettre l\'ambiance : %s'%names(pg))
    # curseur d'ambiance à 0 = coupée, puis remonter
    pg.evaluate("r=>{r.value=0;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))}",pg.locator('input[data-k=amb]').element_handle());w(pg,300)
    chk('-amb' in names(pg),'curseur à 0 coupe l\'ambiance');chk(pg.evaluate("document.querySelectorAll('#ovBody .vol output')[1].textContent")=='coupé','curseur à 0 : coupé')
    clr(pg);pg.evaluate("r=>{r.value=35;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))}",pg.locator('input[data-k=amb]').element_handle());w(pg,300)
    chk('amb' in names(pg),'remonter le curseur relance l\'ambiance')
    # effets coupés : plus aucun effet
    clr(pg);pg.click('.ico[data-m=sfx]');w(pg);pg.click('.sw');w(pg);chk([x for x in names(pg) if x not in('amb','vent','-amb')]==[],'effets coupés : silence : %s'%names(pg))
    o=pg.evaluate("JSON.parse(localStorage.getItem('%s'))"%OK);chk(o.get('sfx')==False and o.get('va')==35 and o.get('amb')==True and o.get('vib')==True,'options gardées : %s'%o)
    # rechargement : réglages gardés
    pg.reload();w(pg,600);unlock(pg);pg.click('.fb[data-p=opts]');w(pg)
    v=pg.evaluate("[...document.querySelectorAll('#ovBody input[type=range]')].map(r=>r.value)");outs=pg.evaluate("[...document.querySelectorAll('#ovBody .vol output')].map(o=>o.textContent)")
    chk(v==['80','35'] and outs==['coupé','35 %'],'réglages après rechargement : %s %s'%(v,outs))
    # remettre les effets en bougeant le curseur
    clr(pg);pg.evaluate("r=>{r.value=60;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))}",pg.locator('input[data-k=sfx]').element_handle());w(pg,300)
    chk(names(pg)==['tap'],'curseur des effets : réactive et fait entendre le clic : %s'%names(pg))
    g=pg.evaluate("window.__nzAC&&1");pg.click('#ovBody .close');w(pg)
    # 11) ambiance coupée au démarrage : rien ne démarre
    pg.evaluate("localStorage.setItem('%s',JSON.stringify({sfx:true,vib:false,amb:false,vs:80,va:50}))"%OK);pg.reload();w(pg,500);unlock(pg)
    chk('amb' not in names(pg),'ambiance désactivée : ne démarre pas')
    pg.evaluate("localStorage.setItem('%s',JSON.stringify({sfx:true,vib:false,amb:true,vs:80,va:50}))"%OK)
    # 12) sommet et run perdu
    put(pg,run((TEAM*10)[:49],caps=16,camps=[10,20,30,40]));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.locator('#ovBody .pk').first.click();w(pg);pg.click('#gW');w(pg,700)
    nm=names(pg);chk(nm[-3:]==['win','cap','top'],'sommet : victoire puis P02 + P15 : %s'%nm)
    L=log(pg);chk(L[-1][1]>L[-2][1]>L[-3][1],'sommet : jingles à la suite')
    put(pg,run(['Ahri','Ahri','Ahri'],team=['Ahri'],caps=1));unlock(pg)
    clr(pg);pg.click('#cur');w(pg);pg.click('#gL');w(pg);pg.click('#ovBody button.defeat');w(pg,700)
    chk(names(pg)==['tap','lose','over'],'run perdu : défaite puis P07 : %s'%names(pg))
    chk('Chute' in pg.inner_text('#ovBody'),'écran run perdu')
    # 13) vent : rafales de temps en temps (horloge accélérée)
    ctx2=ctx_new();pg2=ctx2.new_page();pg2.clock.install();pg2.goto(URL);pg2.wait_for_timeout(800);pg2.mouse.click(5,5);pg2.wait_for_timeout(800)
    pg2.clock.run_for(1000);pg2.wait_for_timeout(500)
    a0=pg2.evaluate("window.__nzSnd.map(x=>x[0])");chk('amb' in a0,'(horloge) ambiance lancée : %s'%a0)
    pg2.clock.run_for(23000);pg2.wait_for_timeout(300);chk(pg2.evaluate("window.__nzSnd.filter(x=>x[0]=='vent').length")==0,'pas de rafale avant 25 s')
    pg2.clock.run_for(5*60*1000);pg2.wait_for_timeout(500);nv=pg2.evaluate("window.__nzSnd.filter(x=>x[0]=='vent').length")
    chk(4<=nv<=13,'rafales en 5 min : %d'%nv)
    # arrière-plan : contexte suspendu puis repris
    pg2.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});document.dispatchEvent(new Event('visibilitychange'))");pg2.wait_for_timeout(400)
    chk(pg2.evaluate("window.__nzAC.state")=='suspended','arrière-plan : son suspendu')
    pg2.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false});document.dispatchEvent(new Event('visibilitychange'))");pg2.wait_for_timeout(400)
    chk(pg2.evaluate("window.__nzAC.state")=='running','retour : son repris');ctx2.close()
    # 14) sons décodés (tous les fichiers) + volume réel des curseurs
    ok=pg.evaluate("Promise.all(%s.map(n=>fetch('snd/'+n+'.mp3').then(r=>r.arrayBuffer()).then(b=>new OfflineAudioContext(1,1,44100).decodeAudioData(b)).then(d=>[n,d.duration]).catch(()=>[n,0])))"%json.dumps(['win','top','lose','cap','start','camp','palier','over','tap','card','jopen','jtab','jclose','team','skin','nick','swap','forge','reroll','amb','vent','feu']))
    chk(all(d>0.004 for _,d in ok),'22 sons décodables : %s'%[x for x in ok if x[1]<=0.004])
    chk([x for x in ok if x[0]=='amb'][0][1]>100,'ambiance longue (boucle de 2 min)')
    # 15) petit écran : Options
    ctx3=ctx_new((360,640));pg3=ctx3.new_page();pg3.goto(URL);pg3.wait_for_timeout(500);put(pg3,run(['Ahri'],caps=0));pg3.click('.fb[data-p=opts]');pg3.wait_for_timeout(300)
    chk(pg3.evaluate("document.querySelector('.sheet').scrollWidth<=document.querySelector('.sheet').clientWidth"),'Options 360 px sans débordement')
    bx=pg3.evaluate("[...document.querySelectorAll('.ico,.vol input,.sw')].map(e=>{const r=e.getBoundingClientRect();return r.right<=innerWidth&&r.height>=32})");chk(all(bx),'Options 360 px : contrôles visibles')
    pg3.screenshot(path=SHOTS+'/s_options_360.png');ctx3.close()
    # 16) hors connexion : sons en cache
    ctx4=ctx_new();pg4=ctx4.new_page();pg4.goto(URL);pg4.wait_for_timeout(2500)
    pg4.evaluate("navigator.serviceWorker.ready");pg4.wait_for_timeout(1500)
    ctx4.set_offline(True);pg4.reload();pg4.wait_for_timeout(1000)
    off=pg4.evaluate("Promise.all(['amb','win','feu','reroll'].map(n=>fetch('snd/'+n+'.mp3').then(r=>r.ok&&r.headers.get('content-length')!=='0').catch(()=>false)))")
    chk(all(off),'hors connexion : sons servis par le cache %s'%off)
    pg4.mouse.click(5,5);pg4.wait_for_timeout(1200);chk('amb' in pg4.evaluate("window.__nzSnd.map(x=>x[0])"),'hors connexion : ambiance joue');ctx4.close()
    chk(errs==[],'erreurs : %s'%errs)
    b.close()
print('t_sons : %d/%d'%(n[0]-len(fails),n[0]))
for f in fails:print(' ÉCHEC',f)
