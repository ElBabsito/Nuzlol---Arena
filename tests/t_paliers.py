# Paliers de récompense (sous-tâche 7) : compteur par champion, frise, verrou, changement unique (3), à volonté (5), légende (7)
import sys,json
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS
serve()
URL='http://127.0.0.1:8765/index.html'
fails=[];n=[0]
def chk(c,msg):
    n[0]+=1
    if not c:fails.append(msg)
def st(pg):return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')||'{}').run")
TEAM=['Ahri','MasterYi','Nunu','Thresh','KSante']
def mk(w,top=None,extra=None,**kw):
    # w : victoires par champion ; on intercale des défaites d'autres champions (morts) et une victoire d'un mort
    seq=[];k=0;ww=dict(w)
    while any(ww.values()):
        c=TEAM[k%5];k+=1
        if ww.get(c):seq.append(c);ww[c]-=1
    log=[];g=0;top=dict(top or {})
    for c in seq:
        g+=1;e={'c':c,'r':'V','t':'x','h':g}
        if top.get(c):e['top']=1;top[c]-=1
        log.insert(0,e)
    g+=1;log.insert(0,{'c':'Zed','r':'D','t':'x','h':g})
    W=len(seq);r={'start':'x','team':list(TEAM),'dead':[{'c':'Zed','t':'x'}],'active':'Ahri','wins':W,'losses':1,'caps':(W+1)//3,'log':log,'reserve':[],
       'camps':[x for x in (10,20,30,40) if x<=W+1],'build':{'Ahri':'AP','MasterYi':'On-hit','Nunu':'Enclume','Thresh':'Tank','KSante':'Tank'}}
    r.update(kw);return r
def put(pg,run):pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",run);pg.reload();pg.wait_for_timeout(300)
def fiche(pg,c):
    if pg.locator('.tscr').count()==0 or pg.is_hidden('#ov'):pg.click('.fb[data-p=team]');pg.wait_for_timeout(150)
    pg.locator(f'.tlist .cw[data-c={c}]').click();pg.wait_for_selector('#fBuild')
def toast(pg):
    pg.click('.frow[data-k=build]');pg.wait_for_timeout(150)
    return pg.inner_text('.ftoast') if pg.locator('.ftoast').count() else ''
W0={'Ahri':1,'MasterYi':3,'Nunu':4,'Thresh':5,'KSante':7}
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp in [(390,844),(360,640)]:
        tag=str(vp[0])
        ctx=b.new_context(viewport={'width':vp[0],'height':vp[1]},has_touch=True,device_scale_factor=2);routes(ctx)
        ctx.add_init_script("localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}')")
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_default_timeout(4000);pg.goto(URL)
        put(pg,mk(W0,top={'KSante':2,'Ahri':1},bchg={'Nunu':1}))
        # 1) compteur : victoires du champion seulement (top 1 compris, défaites et autres champions exclus)
        for c,w in W0.items():
            fiche(pg,c);chk(pg.inner_text('#fW')==str(w),f'{tag} victoires {c}')
            pct=pg.evaluate("parseFloat(document.querySelector('.ptr>i').style.width)");chk(abs(pct-min(w,7)/7*100)<.01,f'{tag} frise {c} {pct}')
            on=pg.evaluate("[...document.querySelectorAll('.pj')].map(j=>j.classList.contains('on'))");chk(on==[w>=2,w>=3,w>=5,w>=7],f'{tag} jalons {c} {on}')
            # libellés de la frise dans la carte, sans débordement
            ov=pg.evaluate("(()=>{const f=document.querySelector('.fcard').getBoundingClientRect();return [...document.querySelectorAll('.pj em')].every(e=>{const r=e.getBoundingClientRect();return r.left>=f.left-1&&r.right<=f.right+1&&r.bottom<=f.bottom+1})})()")
            chk(ov,f'{tag} libellés de la frise hors de la carte {c}')
            leg=pg.locator('.fcard.leg').count()==1;chk(leg==(w>=7),f'{tag} cadre légendaire fiche {c}')
            pg.click('#fBack');pg.wait_for_timeout(150)
        # Équipe : légende sur K'Santé seulement, gemmes et reflet
        chk(pg.locator('.tlist .cw.leg').count()==1 and pg.locator('.tlist .cw.leg').get_attribute('data-c')=='KSante',f'{tag} légende équipe')
        chk(pg.locator('.lgw .gem').count()==4 and pg.locator('.cw.leg .shn').count()==1,f'{tag} gemmes / reflet')
        g=pg.evaluate("[...document.querySelectorAll('.lgw .gem')].every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})");chk(g,f'{tag} gemmes dans l\'écran')
        if vp[0]==390:pg.screenshot(path=SHOTS+'/p_equipe.png')
        # 2) verrou < 2 : message, pas d'écran
        fiche(pg,'Ahri');t=toast(pg);chk(t=='Encore 1 victoire pour changer de build' and pg.locator('.bscr').count()==0,f'{tag} verrou Ahri : {t}')
        t=toast(pg);chk(pg.locator('.ftoast').count()==1,f'{tag} un seul message')
        chk(pg.locator('.frow.lock').count()==1 and pg.inner_text('.frow[data-k=build] .ch')=='',f'{tag} ligne verrouillée sans chevron')
        pg.wait_for_timeout(2000);chk(pg.locator('.ftoast').count()==0,f'{tag} message disparaît')
        pg.click('#fBack')
        # Nunu : changement déjà utilisé, à volonté dans 1 victoire (singulier)
        fiche(pg,'Nunu');t=toast(pg);chk(t=='Changement utilisé · à volonté dans 1 victoire',f'{tag} Nunu : {t}')
        chk(pg.evaluate("[...document.querySelectorAll('.pj em')][0].textContent")=='utilisé',f'{tag} jalon utilisé')
        pg.click('#fBack')
        # 3) palier 3 : Maître Yi
        fiche(pg,'MasterYi');chk(pg.locator('.frow.lock').count()==0 and pg.inner_text('.frow[data-k=build] .ch')=='›',f'{tag} Yi déverrouillé')
        pg.click('.frow[data-k=build]');pg.wait_for_selector('.bscr')
        chk(pg.locator('.brw').count()==9 and [pg.locator('.brw b').nth(i).inner_text() for i in range(9)]==['AP','Tank','Bruiser','Létalité','Tireur','On-hit','AD','Support','Enclume'],f'{tag} 9 builds')
        chk(pg.locator('.brw>i svg').count()==9 and all(pg.locator('.brw>i svg').nth(i).evaluate("s=>s.innerHTML.length>10") for i in range(9)),f'{tag} 9 icônes')
        chk(pg.locator('.brw.now').count()==1 and pg.locator('.brw.now').get_attribute('data-b')=='On-hit' and 'actuel' in pg.inner_text('.brw.now'),f'{tag} build actuel marqué')
        chk('1 changement' in pg.inner_text('.bscr .shd') and "Maître Yi" in pg.inner_text('.bscr .shd'),f'{tag} titre')
        chk(pg.is_disabled('#bOk') and pg.inner_text('#bOk').upper()=='BUILD ACTUEL',f'{tag} bouton grisé au départ')
        pg.locator('.brw.now').click();chk(pg.is_disabled('#bOk'),f'{tag} toucher le build actuel ne fait rien')
        ok=pg.evaluate("(()=>{const r=document.getElementById('bOk').getBoundingClientRect();return r.bottom<=innerHeight+1&&r.top>=0})()");chk(ok,f'{tag} bouton visible')
        pg.locator('.brw[data-b=Létalité]').click();chk(pg.inner_text('#bOk').upper()=='PRENDRE LÉTALITÉ' and pg.locator('.brw.on').count()==1,f'{tag} sélection')
        pg.locator('.brw[data-b=AD]').click();chk(pg.inner_text('#bOk').upper()=='PRENDRE AD' and pg.locator('.brw.on').count()==1,f'{tag} changement de sélection')
        if vp[0]==390:pg.screenshot(path=SHOTS+'/p_choix.png')
        pg.click('#bOk');pg.wait_for_timeout(200)
        chk('passe en AD ?' in pg.text_content('#ovBody') and 'seul changement' in pg.inner_text('#ovBody'),f'{tag} confirmation')
        pg.click('button:has-text("Annuler")');pg.wait_for_selector('.bscr')
        chk(pg.locator('.brw.on').get_attribute('data-b')=='AD' and st(pg)['build']['MasterYi']=='On-hit',f'{tag} annuler garde la sélection sans rien changer')
        pg.click('#bOk');pg.wait_for_timeout(200);pg.click('button:has-text("Confirmer")');pg.wait_for_selector('#fBuild')
        r=st(pg);chk(r['build']['MasterYi']=='AD' and r['bchg']=={'Nunu':1,'MasterYi':1},f'{tag} changement enregistré {r.get("bchg")}')
        chk(pg.inner_text('#fBuild')=='AD' and pg.locator('.frow.lock').count()==1,f'{tag} fiche après changement')
        t=toast(pg);chk(t=='Changement utilisé · à volonté dans 2 victoires',f'{tag} après usage : {t}')
        pg.reload();pg.wait_for_timeout(300);fiche(pg,'MasterYi');chk(pg.inner_text('#fBuild')=='AD' and pg.locator('.frow.lock').count()==1,f'{tag} rechargement')
        pg.click('#fClose')
        # 4) palier 5 : Thresh, à volonté, sans confirmation, plusieurs fois
        fiche(pg,'Thresh');
        for bb in ['Support','Enclume','Tank']:
            pg.click('.frow[data-k=build]');pg.wait_for_selector('.bscr');chk('à volonté' in pg.inner_text('.bscr .shd'),f'{tag} à volonté')
            pg.locator(f'.brw[data-b={bb}]').click();pg.click('#bOk');pg.wait_for_selector('#fBuild');chk(pg.inner_text('#fBuild')==bb,f'{tag} Thresh {bb}')
        chk('Thresh' not in (st(pg).get('bchg') or {}),f'{tag} à volonté ne consomme rien')
        pg.click('.frow[data-k=build]');pg.wait_for_selector('.bscr');pg.click('#bClose');chk(pg.is_hidden('#ov'),f'{tag} fermer depuis le choix')
        fiche(pg,'Thresh');pg.click('.frow[data-k=build]');pg.wait_for_selector('.bscr');pg.click('#bBack');chk(pg.locator('#fBuild').count()==1,f'{tag} retour vers la fiche')
        pg.click('#fClose')
        # 5) gagner des victoires en jouant : Ahri 1 -> 2 (déverrouillé), K'Santé déjà légende ; relances seulement au top 1
        rr0=st(pg).get('rerolls',0)
        pg.click('#cur');pg.wait_for_selector('#gW');pg.locator('.pick .pk[data-c=Ahri]').click();pg.click('#gW');pg.wait_for_timeout(700)
        while not pg.is_hidden('#ov'):
            if pg.locator('#cpOk').count():pg.locator('.cw').nth(0).click();pg.click('#cpOk');pg.wait_for_timeout(300);continue
            if pg.locator('.camp').count():pg.click('#campGo');pg.wait_for_timeout(300);continue
            if pg.locator('button:has-text("Continuer")').count():pg.click('button:has-text("Continuer")');pg.wait_for_timeout(300);continue
            break
        chk(st(pg).get('rerolls',0)==rr0,f'{tag} une victoire simple ne donne pas de relance')
        fiche(pg,'Ahri');chk(pg.inner_text('#fW')=='2' and pg.locator('.frow.lock').count()==0,f'{tag} Ahri débloquée en jouant')
        pg.click('#fClose')
        pg.click('#cur');pg.wait_for_selector('#gT');pg.locator('.pick .pk[data-c=Ahri]').click();pg.click('#gT');pg.wait_for_timeout(700)
        chk(st(pg).get('rerolls',0)==rr0+1,f'{tag} top 1 : +1 relance')
        if pg.locator('#bOk').count():pg.click('#bOk')
        pg.evaluate("document.getElementById('ov').hidden=true")
        # 6) recrue : repart de 0, champion mort : fiche inaccessible
        put(pg,mk({'Ahri':1,'MasterYi':1,'Nunu':1,'Thresh':1,'KSante':1}))
        fiche(pg,'KSante');chk(pg.inner_text('#fW')=='1' and pg.locator('.fcard.leg').count()==0,f'{tag} pas de légende à 1')
        pg.evaluate("openFiche=undefined") if False else None
        # 7) ancienne sauvegarde sans bchg, mouvement réduit
        r=mk(W0);r.pop('bchg',None);put(pg,r);fiche(pg,'Nunu');pg.click('.frow[data-k=build]');chk(pg.locator('.bscr').count()==1,f'{tag} ancien run : changement dispo à 4')
        pg.click('#bClose')
        if errs:fails.append(f'{tag} erreurs JS '+str(errs[:3]))
        ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce');routes(ctx);pg=ctx.new_page();pg.goto(URL);put(pg,mk(W0))
    pg.click('.fb[data-p=team]');chk(pg.evaluate("getComputedStyle(document.querySelector('.shn')).animationName")=='none','mouvement réduit : reflet arrêté')
    b.close()
print(f'{n[0]} vérifications');print('ÉCHECS',fails[:15]) if fails else print('AUCUN ÉCHEC');sys.exit(1 if fails else 0)
