exec(open('/tmp/att/test.py').read().split('with sync_playwright')[0])
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900});pg.on('pageerror',lambda e:print('ERR',e));pg.on('response',lambda r:r.status>399 and print(r.status,r.url));pg.goto('http://127.0.0.1:8790/');pg.evaluate("v=>{localStorage.setItem('lignees',JSON.stringify({Ahri:{l:v,ok:true,note:'',t:1}}));localStorage.setItem('lignees-cur','1');localStorage.setItem('muet','1')}",V);pg.reload();pg.wait_for_selector('.nm');pg.click('#vo');pg.wait_for_selector('.ar .li');pg.wait_for_timeout(1500);print(pg.locator('.ar .li').count());pg.hover('.ar .li >> nth=2');pg.wait_for_timeout(900);pg.screenshot(path='/tmp/att/ap1.png')
    pg.click('[data-y="2"]');pg.wait_for_selector('.fin',timeout=60000);pg.wait_for_timeout(1500);print(pg.inner_text('.fin'));pg.screenshot(path='/tmp/att/ap2.png');b.close()
