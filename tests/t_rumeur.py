# rumeur de l'arène (31/12) : elle tourne tant que la herse est ouverte, s'arrête quand le champion entre ou quand on quitte l'écran (croix, Espace), jamais deux à la fois ; PC et téléphone en paysage (12 vérifs, 40 s)
import os,sys
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.environ['NZROOT']=A;_a=sys.argv;sys.argv=[A+'/tools/film/essai.py'];exec(open(sys.argv[0]).read()) # argv laissé tel quel : srv garde alors la vraie entrée animée
E="__nzSnd.map(x=>x[0]).filter(x=>/ar-foule|ar-d/.test(x)).map(x=>({'ar-foule':'+','-ar-foule':'-','ar-d':'H'})[x]).join('')";n=ko=0
def ok(m,a,b):
    global n,ko;n+=1
    if a!=b:ko+=1;print('ECHEC',m,a,'au lieu de',b)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for W,H,ph in((1440,900,False),(873,393,True)):
        c=b.new_context(viewport={'width':W,'height':H},service_workers='block',**({'is_mobile':True,'has_touch':True} if ph else {}));c.add_init_script('window.__nzSnd=[]');srv.routes(c,ph=ph);pg=c.new_page();pg.on('pageerror',lambda e:ok('erreur JS',str(e),''))
        r=run(8);r.pop('ev');pg.goto('http://127.0.0.1:8765/index.html');pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(2500)
        (pg.touchscreen.tap if ph else pg.mouse.click)(5,5)
        f=pg.wait_for_selector('#jeu',state='attached').content_frame() if ph else pg;f.evaluate("document.dispatchEvent(new Event('pointerdown',{bubbles:true}));dispatchEvent(new Event('pointerdown'))");pg.wait_for_timeout(1200)
        clic=lambda s:f.evaluate("s=>document.querySelector(s).click()",s);etat=lambda m,v,t:(pg.wait_for_timeout(t),ok(('tél ' if ph else 'PC ')+m,f.evaluate(E),v))
        clic('#cur');f.wait_for_selector('.arn.p1');etat('herse ouverte','+',1200);clic('.arx');etat('croix','+-',1500)
        clic('#cur');f.wait_for_selector('.arn.p1');etat('rouvert','+-+',1200);clic('#gE');etat('il entre','+-+H-',2600);clic('#gC');etat('changer de champion','+-+H-+',900)
        if ph:clic('.arx')
        else:pg.keyboard.press('Space')
        etat('on quitte','+-+H-+-',1500);c.close()
    b.close()
print(f't_rumeur : {n-ko}/{n}');sys.exit(ko>0)
