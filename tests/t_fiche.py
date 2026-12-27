import json,sys
from playwright.sync_api import sync_playwright
from srv import serve,routes,SHOTS,ROOT
serve()
URL='http://127.0.0.1:8765/index.html'
ok=0;fails=[]
def check(c,msg):
    global ok
    if c: ok+=1
    else: fails.append(msg);print('ÉCHEC',msg)
STATE={'run':{'start':'10/12 19:00','team':['Ahri','Garen','Jinx','Lux','Thresh'],'dead':[{'c':'Zed','t':'x'}],'active':'Ahri','wins':10,'losses':1,'caps':3,'camps':[10],'reserve':[],
 'log':[{'c':'Ahri','r':'V','t':'x','h':11},{'c':'Ahri','r':'V','t':'x','h':10,'top':1},{'c':'Garen','r':'V','t':'x','h':9},{'c':'Thresh','r':'C','t':'x','h':9},{'c':'Ahri','r':'V','t':'x','h':8,'top':1},{'c':'Zed','r':'D','t':'x','h':7},{'c':'Ahri','r':'V','t':'x','h':6},{'c':'Lux','r':'C','t':'x','h':6},{'c':'Ahri','r':'V','t':'x','h':5},{'c':'Ahri','r':'V','t':'x','h':4},{'c':'Jinx','r':'C','t':'x','h':3},{'c':'Ahri','r':'V','t':'x','h':3},{'c':'Ahri','r':'V','t':'x','h':2},{'c':'Ahri','r':'V','t':'x','h':1}],'rerolls':2,'top1':2}}
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp in [(390,844),(360,640)]:
        ctx=b.new_context(service_workers='block',viewport={'width':vp[0],'height':vp[1]},device_scale_factor=2,has_touch=True);routes(ctx)
        ctx.add_init_script("if(!sessionStorage.getItem('init')){localStorage.setItem('nuzlocke-arena-v2',%s);localStorage.setItem('nuzlocke-arena-opts','{\"sfx\":false,\"vib\":false}');sessionStorage.setItem('init','1')}"%json.dumps(json.dumps(STATE)))
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
        pg.goto(URL);pg.wait_for_timeout(500)
        tag=f'{vp[0]}x{vp[1]}'
        pg.click('.fb[data-p=team]');pg.wait_for_timeout(350)
        check(pg.locator('.tlist .cw').count()==5,'5 cadres '+tag)
        pg.locator('.tlist .cw').first.click();pg.wait_for_timeout(500)
        check(pg.locator('.fscr').count()==1,'fiche ouverte '+tag)
        check(pg.inner_text('#fName b')=='Ahri','nom Ahri '+tag)
        check(pg.inner_text('#fW')=='9' and pg.inner_text('#fT')=='2',f"stats Ahri 9/2 got {pg.inner_text('#fW')}/{pg.inner_text('#fT')} "+tag)
        check('victoires' in pg.inner_text('.fstats').lower(),'pluriel victoires')
        check(pg.locator('.fname .add').count()==0 and 'surnom' not in pg.inner_text('#fName').lower(),'pas de mention « Ajouter un surnom »')
        if vp[0]==390: pg.screenshot(path=SHOTS+'/1_fiche_ahri.png')
        # visible sans débordement horizontal
        sw=pg.evaluate("document.querySelector('.fscr').scrollWidth<=document.querySelector('.fscr').clientWidth")
        check(sw,'pas de débordement horizontal '+tag)
        rows_vis=pg.evaluate("(()=>{const r=document.querySelector('.frows').getBoundingClientRect();return r.bottom<=innerHeight+1})()")
        check(rows_vis or vp[1]==640,'lignes visibles sans défiler '+tag)
        if vp[1]==640:
            pg.evaluate("document.querySelector('.frows').scrollIntoView()");pg.wait_for_timeout(200)
            check(pg.evaluate("document.querySelector('.frows').getBoundingClientRect().bottom<=innerHeight+1"),'lignes atteignables en défilant 360x640')
            pg.screenshot(path=SHOTS+'/6_fiche_360.png');pg.evaluate("document.querySelector('.fscr').scrollTop=0")
        # ligne Build (6d) : pastille du build
        check(pg.inner_text('#fBuild').strip()!='' and 'bientôt' not in pg.inner_text('#ovBody').lower(),'ligne Build : pastille, plus de « bientôt »')
        check(pg.locator('.fcard.leg').count()==1 and pg.locator('.lgf .gem').count()==4,'Ahri 9 victoires : cadre légendaire')
        pg.click('.frow[data-k=build]');pg.wait_for_timeout(300)
        check(pg.locator('.bscr .brw').count()==9 and 'à volonté' in pg.inner_text('.bscr .shd'),'Ahri : choix du build à volonté')
        pg.click('#bBack');pg.wait_for_timeout(300)
        # surnom : annuler
        pg.click('#fName');pg.wait_for_timeout(300)
        check(pg.locator('.nkov').count()==1,'éditeur ouvert')
        check(pg.evaluate("document.activeElement.id")=='nkIn','focus input')
        if vp[0]==390:
            pg.fill('#nkIn','Kitsune');pg.screenshot(path=SHOTS+'/2_surnom_edition.png')
        pg.click('#nkNo');pg.wait_for_timeout(150)
        check(pg.locator('.nkov').count()==0 and pg.inner_text('#fName b')=='Ahri','annuler ne change rien')
        # surnom : valider avec espaces
        pg.click('#fName');pg.wait_for_timeout(200);pg.fill('#nkIn','   La   Renarde  ');pg.click('#nkOk');pg.wait_for_timeout(500)
        check(pg.inner_text('#fName b')=='La Renarde','surnom nettoyé')
        check(pg.locator('#fName .sub').count()==0 and 'AHRI' not in pg.inner_text('#fName').upper(),'le surnom remplace le nom')
        if vp[0]==390: pg.screenshot(path=SHOTS+'/3_fiche_surnom.png')
        # retour équipe montre le surnom
        pg.click('#fBack');pg.wait_for_timeout(400)
        check(pg.locator('.tlist .cw').first.locator('b').inner_text()=='La Renarde','surnom dans l\'équipe')
        check(pg.locator('.tlist .cw').first.locator('.cd i').count()==0 and 'AHRI' not in pg.locator('.tlist .cw').first.inner_text().upper(),'le surnom remplace le nom dans l\'équipe')
        if vp[0]==390: pg.screenshot(path=SHOTS+'/4_equipe_surnom.png')
        # Garen : Entrée, puis Échap, puis long/XSS
        pg.locator('.tlist .cw').nth(1).click();pg.wait_for_timeout(400)
        check(pg.inner_text('#fW')=='1' and pg.inner_text('#fT')=='0','stats Garen 1/0')
        check('victoire' in pg.inner_text('.fstats').lower() and 'victoires' not in pg.inner_text('.fstats').lower(),'singulier victoire')
        pg.click('#fName');pg.wait_for_timeout(200);pg.fill('#nkIn','<img src=x onerror=alert(1)>Demacia!!!!!');pg.press('#nkIn','Enter');pg.wait_for_timeout(400)
        t=pg.inner_text('#fName b');check(len(t)<=16 and t.startswith('<img'),'XSS affiché en texte et 16 car. max: '+t)
        check(pg.locator('.fscr img').count()==0,'aucune balise injectée')
        pg.click('#fName');pg.wait_for_timeout(200);pg.fill('#nkIn','Autre');pg.press('#nkIn','Escape');pg.wait_for_timeout(200)
        check(pg.inner_text('#fName b')==t,'Échap annule')
        # retirer le surnom
        pg.click('#fName');pg.wait_for_timeout(200);pg.click('#nkDel');pg.wait_for_timeout(400)
        check(pg.inner_text('#fName b')=='Garen','retirer surnom')
        # surnom = nom du champion => pas de surnom
        pg.click('#fName');pg.wait_for_timeout(200);pg.fill('#nkIn','Garen');pg.click('#nkOk');pg.wait_for_timeout(300)
        check(pg.evaluate("!(JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run.nick||{}).Garen"),'surnom identique au nom ignoré')
        # clic sur le fond ferme l'éditeur
        pg.click('#fName');pg.wait_for_timeout(200);pg.mouse.click(10,10);pg.wait_for_timeout(200)
        check(pg.locator('.nkov').count()==0,'fond ferme éditeur')
        # fermer
        pg.click('#fClose');pg.wait_for_timeout(200);check(pg.is_hidden('#ov'),'fermer fiche')
        # rechargement : surnom gardé
        pg.reload();pg.wait_for_timeout(500)
        check(pg.evaluate("JSON.parse(localStorage.getItem('nuzlocke-arena-v2')).run.nick.Ahri")=='La Renarde','surnom persistant')
        # menu de game : surnom
        pg.click('#cur');pg.wait_for_timeout(300)
        check('La Renarde' in pg.inner_text('#ovBody'),'surnom dans choix du champion joué')
        if vp[0]==390: pg.screenshot(path=SHOTS+'/5_choix_game.png')
        # victoire avec Ahri => stats +1
        pg.locator('.pk[data-c=Ahri]').click();pg.click('#gW');pg.wait_for_timeout(500)
        while pg.locator('#cpOk').count():
            pg.locator('.cw').first.click();pg.click('#cpOk');pg.wait_for_timeout(400)
            if pg.locator('text=Continuer').count():pg.click('text=Continuer');pg.wait_for_timeout(400)
        if not pg.is_hidden('#ov'):
            pg.keyboard.press('Escape');
        pg.evaluate("document.getElementById('ov').hidden=true")
        pg.click('.fb[data-p=team]');pg.wait_for_timeout(300);pg.locator('.cw[data-c=Ahri]').click();pg.wait_for_timeout(300)
        check(pg.inner_text('#fW')=='10','stats à jour après victoire')
        # fiche d'un champion mort -> retour équipe
        pg.evaluate("document.getElementById('ov').hidden=true")
        check(len(errs)==0,'aucune erreur JS '+tag+' '+str(errs[:3]))
        ctx.close()
    b.close()
print(f'OK {ok} / {ok+len(fails)}');sys.exit(1 if fails else 0)
