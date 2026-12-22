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
        # 22/12 : plus de galerie, le skin change en évoluant (t_evolutions) ; la ligne le dit et n'ouvre rien
        pg.click('.frow[data-k=skin]');check(pg.inner_text('.ftoast')=='Le skin change en évoluant' and pg.locator('.sgrid').count()==0,'plus de galerie '+tag);pg.click('#fClose')
        for c,n in (('Ahri',4),('Fiddlesticks',SK['Fiddlesticks'][2][0])):
            pg.evaluate("([c,n])=>{const s=JSON.parse(localStorage.getItem('nuzlocke-arena-v2'));s.run.skin={[c]:n};localStorage.setItem('nuzlocke-arena-v2',JSON.stringify(s))}",[c,n]);pg.reload();pg.wait_for_timeout(600);pg.click('.fb[data-p=team]');pg.wait_for_timeout(300)
            check(f'skins/p/{c}_{n}.webp' in pg.locator(f'.cw[data-c={c}] .cd').get_attribute('style'),f'cadre Équipe = skin {c}')
            pg.locator(f'.cw[data-c={c}]').click();pg.wait_for_timeout(600)
            check(pg.inner_text('#fSkin')==dict(SK[c])[n],f'nom du skin {c} : '+pg.inner_text('#fSkin'))
            check(f'skins/p/{c}_{n}.webp' in pg.get_attribute('.fpic','style'),f'illustration fiche {c}')
            check(pg.evaluate("(()=>{const i=new Image();return new Promise(r=>{i.onload=()=>r(true);i.onerror=()=>r(false);i.src=getComputedStyle(document.querySelector('.fpic')).backgroundImage.match(/url\\(\"([^\"]+)\"/)[1]})})()"),f'illustration {c} chargée')
            if big and c=='Ahri':pg.screenshot(path=SHOTS+'/s3_fiche_skin.png')
            pg.click('#fClose')
        check(len(errs)==0,'erreurs JS '+tag+str(errs[:2]))
        ctx.close()
    b.close()
print(f'OK {ok} / {ok+len(fails)}');sys.exit(1 if fails else 0)
