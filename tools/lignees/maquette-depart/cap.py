import os,sys,re
os.environ.update(NZFONTS='/home/claude/mock/f',NZHTML='/home/claude/mock/index.html',NZSHOTS='/home/claude/mock/shots')
R='/home/claude/nuzlol---arena';__file__=R+'/tools/captures/inventaire.py';sys.argv=[__file__]
exec(open(__file__).read().split("if __name__")[0])
V=re.sub(r'<meta name="viewport"[^>]*>','<meta name="viewport" content="width=1280">',HTML)
c1="evTree('Darius',[{s:[2],e:['ombre'],n:'Lignée obscure'},{s:[1],e:['feu'],n:'Lignée du brasier',d:[{n:'Lignée du brasier',e:'feu'},{n:'Lignée divine',e:'victoire'}]}]);0"
c2="evTree('Darius',[{s:[16],e:['feu'],n:'Lignée du brasier'},{s:[15],e:['victoire'],n:'Lignée divine'}],{t:'Choisis sa lignée',li:1});0"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for m in ('pc','tel'):
        for n,js,sk in (('3v',c1,0),('5v',c2,1)):
            c=b.new_context(viewport={'width':1920,'height':1080},service_workers='block') if m=='pc' else b.new_context(viewport={'width':873,'height':393},device_scale_factor=2.2,is_mobile=True,has_touch=True,service_workers='block')
            srv.routes(c,ev=False,evo=True,ph=True);c.route(lambda u:'index.html' in u,lambda q:q.fulfill(status=200,content_type='text/html',body=HTML));pg=c.new_page();pg.on('pageerror',lambda e:print('JS',e))
            pg.goto('http://127.0.0.1:8765/index.html');r=run(9);noev(r);r['team']=['Darius']+r['team'][1:];r['active']='Darius';r.setdefault('skin',{})
            if sk:r['skin']['Darius']=1
            pg.evaluate("r=>localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}))",r);pg.reload();pg.wait_for_timeout(900)
            f=pg
            if m=='tel':
                pg.wait_for_selector('#jeu',state='attached');f=pg.query_selector('#jeu').content_frame();f.wait_for_load_state()
            f.wait_for_function('!!window.__E',timeout=9000);f.evaluate("s=>window.__E(s)",js);f.wait_for_selector('.li');pg.wait_for_timeout(1500);pg.screenshot(path=f'shots/{m}-{n}.png')
            k=f.locator('.li').nth(1)
            k.hover() if m=='pc' else k.tap()
            pg.wait_for_timeout(1500);pg.screenshot(path=f'shots/{m}-{n}-survol.png');c.close()
    b.close()
