import json,sys
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS,ROOT
serve()
URL='http://127.0.0.1:8765/index.html'
SK=json.load(open(ROOT+'/skins.json'))
ok=0;fails=[]
def check(c,msg):
    global ok
    if c: ok+=1
    else: fails.append(msg);print('ÉCHEC',msg)
ST={'run':{'start':'x','team':['Ahri','Fiddlesticks','Jinx','Lux','Garen'],'dead':[],'active':'Ahri','wins':4,'losses':0,'caps':1,'camps':[],'reserve':[],'log':[{'c':'Ahri','r':'V','t':'x','h':4}],'rerolls':0,'top1':0}}
def run(pg):return pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run")
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp in [(390,844),(360,640)]:
        tag='%dx%d'%vp;big=vp[0]==390
        ctx=b.new_context(service_workers='block',viewport={'width':vp[0],'height':vp[1]},device_scale_factor=2,has_touch=True);routes(ctx)
        ctx.add_init_script("if(!sessionStorage.getItem('i')){localStorage.setItem('nuzlocke-arena-v2',%s);localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}');sessionStorage.setItem('i','1')}"%json.dumps(json.dumps(ST)))
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(URL);pg.wait_for_timeout(600)
        pg.click('.fb[data-p=team]');pg.wait_for_timeout(300);pg.locator('.cw[data-c=Ahri]').click();pg.wait_for_timeout(400)
        check(pg.inner_text('#fSkin')=='Classique','ligne skin Classique '+tag)
        pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.wait_for_timeout(900)
        n=len(SK['Ahri'])
        check(pg.locator('.st').count()==n,'nb tuiles Ahri '+tag)
        check(pg.inner_text('.shd small')==str(n),'compteur '+tag)
        check(pg.locator('.st[data-n="0"] .worn').count()==1 and pg.locator('.worn').count()==1,'badge Porté unique sur Classique')
        check(pg.is_disabled('#sOk') and 'porté' in pg.inner_text('#sOk').lower(),'bouton désactivé au départ')
        loaded=pg.evaluate("[...document.querySelectorAll('.st img')].slice(0,4).every(i=>i.complete&&i.naturalWidth>0)")
        check(loaded,'images des premières tuiles chargées')
        check(pg.evaluate("document.querySelector('.sgrid').scrollWidth<=document.querySelector('.sgrid').clientWidth"),'pas de débordement '+tag)
        check(pg.evaluate("document.getElementById('sOk').getBoundingClientRect().bottom<=innerHeight"),'bouton visible '+tag)
        if big:pg.screenshot(path=SHOTS+'/s1_galerie.png')
        pg.locator('.st[data-n="4"]').click();pg.wait_for_timeout(250)
        check(pg.locator('.st.on').count()==1 and pg.get_attribute('.st[data-n="4"]','aria-checked')=='true','sélection popstar')
        check(not pg.is_disabled('#sOk') and pg.inner_text('#sOk').lower()=='porter ce skin','bouton actif')
        if big:pg.screenshot(path=SHOTS+'/s2_selection.png')
        # retour sans valider : rien ne change
        pg.click('#sBack');pg.wait_for_timeout(300)
        check(pg.inner_text('#fSkin')=='Classique' and not (run(pg).get('skin') or {}).get('Ahri'),'retour sans valider ne change rien')
        # valider
        pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.locator('.st[data-n="4"]').click();pg.click('#sOk');pg.wait_for_timeout(500)
        nm4=dict(SK['Ahri'])[4]
        check(pg.inner_text('#fSkin')==nm4,'nom du skin dans la fiche: '+pg.inner_text('#fSkin'))
        check('skins/c/Ahri_4.webp' in pg.get_attribute('.fpic','style'),'illustration fiche = skin')
        check(run(pg)['skin']['Ahri']==4,'skin enregistré')
        pg.wait_for_timeout(700)
        if big:pg.screenshot(path=SHOTS+'/s3_fiche_skin.png')
        pg.click('#fBack');pg.wait_for_timeout(500)
        check('skins/c/Ahri_4.webp' in pg.locator('.cw[data-c=Ahri] .cd').get_attribute('style'),'cadre Équipe = skin')
        if big:pg.wait_for_timeout(500);pg.screenshot(path=SHOTS+'/s4_equipe_skin.png')
        # rechargement
        pg.reload();pg.wait_for_timeout(600);pg.click('.fb[data-p=team]');pg.wait_for_timeout(300);pg.locator('.cw[data-c=Ahri]').click();pg.wait_for_timeout(600)
        check(pg.inner_text('#fSkin')==nm4,'persistance après rechargement')
        pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.wait_for_timeout(300)
        check(pg.locator('.st[data-n="4"] .worn').count()==1 and pg.get_attribute('.st[data-n="4"]','aria-checked')=='true','Porté sur popstar et présélectionné')
        # retour au classique
        pg.locator('.st[data-n="0"]').click();pg.click('#sOk');pg.wait_for_timeout(400)
        check(pg.inner_text('#fSkin')=='Classique' and 'Ahri' not in (run(pg).get('skin') or {}),'retour au Classique')
        check('skins/' not in pg.evaluate("getComputedStyle(document.querySelector('.fpic')).backgroundImage"),'illustration locale pour Classique')  # l'image affichée (le style porte aussi --vt, l'illustration verticale du PC)
        # Fiddlesticks : bonne casse d'URL
        pg.click('#fBack');pg.wait_for_timeout(300);pg.locator('.cw[data-c=Fiddlesticks]').click();pg.wait_for_timeout(300)
        pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.wait_for_timeout(800)
        check(pg.locator('.st').count()==len(SK['Fiddlesticks']),'tuiles Fiddlesticks')
        check(pg.evaluate("[...document.querySelectorAll('.st img')].every(i=>i.src.includes('/skins/l/Fiddlesticks_')&&i.naturalWidth>0)"),'images Fiddlesticks (nom différent chez Riot)')
        check(pg.evaluate("[...document.querySelectorAll('.st img')].slice(0,4).every(i=>i.naturalWidth>0)"),'images Fiddlesticks chargées')
        pg.locator('.st').nth(2).click();pg.click('#sOk');pg.wait_for_timeout(600)
        check(pg.evaluate("(()=>{const i=new Image();return new Promise(r=>{i.onload=()=>r(true);i.onerror=()=>r(false);i.src=getComputedStyle(document.querySelector('.fpic')).backgroundImage.match(/url\\(\"([^\"]+)\"/)[1]})})()"),'illustration Fiddlesticks skin chargée')
        # fermer depuis l'écran de skin
        pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.click('#sClose');pg.wait_for_timeout(200)
        check(pg.is_hidden('#ov'),'fermer depuis skins')
        check(len(errs)==0,'erreurs JS '+tag+str(errs[:2]))
        ctx.close()
    # image manquante + hors connexion
    ctx=b.new_context(service_workers='block',viewport={'width':390,'height':844});routes(ctx)
    ctx.route('**/skins/l/Jinx_1.webp',lambda r:r.fulfill(status=404,body=''))
    ctx.add_init_script("if(!sessionStorage.getItem('i')){localStorage.setItem('nuzlocke-arena-v2',%s);sessionStorage.setItem('i','1')}"%json.dumps(json.dumps(ST)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(600);pg.click('.fb[data-p=team]');pg.locator('.cw[data-c=Jinx]').click();pg.click('.frow[data-k=skin]');pg.wait_for_selector('.sgrid');pg.wait_for_timeout(800)
    check(pg.get_attribute('.st[data-n="1"] img','src')=='art/Jinx.webp' and 'skl' in pg.get_attribute('.st[data-n="1"] img','class'),'image manquante : illustration de secours')
    ctx.close()
    ctx=b.new_context(service_workers='block',viewport={'width':390,'height':844});routes(ctx)
    ctx.route('**/skins.json',lambda r:r.abort())
    ctx.add_init_script("if(!sessionStorage.getItem('i')){localStorage.setItem('nuzlocke-arena-v2',%s);sessionStorage.setItem('i','1')}"%json.dumps(json.dumps(ST)))
    pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.wait_for_timeout(2000);pg.click('.fb[data-p=team]');pg.locator('.cw[data-c=Ahri]').click();pg.click('.frow[data-k=skin]');pg.wait_for_timeout(600)
    check('connexion' in pg.inner_text('.sload'),'message hors connexion')
    pg.click('#sBack');pg.wait_for_timeout(200);check(pg.locator('.fscr').count()==1,'retour fiche hors connexion')
    check(len(errs)==0,'erreurs JS hors ligne '+str(errs[:2]))
    b.close()
print(f'OK {ok} / {ok+len(fails)}');sys.exit(1 if fails else 0)
