import json,http.server,functools,threading,socketserver
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
S=socketserver.ThreadingTCPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/mock/at'));P=S.server_address[1];threading.Thread(target=S.serve_forever,daemon=True).start()
D=json.load(open('/home/claude/db.json'))['Darius']
with sync_playwright() as p:
    b=p.chromium.launch()
    for m,w,h in (('pc',1920,1080),('pcs',1280,720),('tel',393,873),('paysage',873,393)):
        t=m in('tel','paysage');c=b.new_context(viewport={'width':w,'height':h},is_mobile=t,has_touch=t,device_scale_factor=2.2 if t else 1);pg=c.new_page();pg.on('pageerror',lambda e:print(m,'ERR',e))
        U=f'http://127.0.0.1:{P}/';pg.goto(U);pg.evaluate("d=>{localStorage.setItem('lignees',JSON.stringify({Darius:d}));localStorage.setItem('lignees-cur','25')}",D);pg.reload();pg.wait_for_selector('.com');pg.wait_for_timeout(500)
        pg.screenshot(path=f'shots/at-{m}.png',full_page=t)
        (pg.tap if t else pg.click)('.com .case');pg.wait_for_timeout(600);pg.screenshot(path=f'shots/at-{m}-clic.png');c.close()
    b.close()
