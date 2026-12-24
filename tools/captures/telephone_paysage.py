src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'inventaire.py')).read().split("if __name__")[0]
import sys;sys.argv=['x'];exec(src)
os.makedirs(OUT,exist_ok=True);import re
V=re.sub(r'<meta name="viewport"[^>]*>','<meta name="viewport" content="width=1280">',HTML);assert V!=HTML
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for n,g,f,js in S:
        if n[:2] not in('00','50','40','41','42','43','33','34','32','06','17','22','30','52'): continue
        c=b.new_context(viewport={'width':873,'height':393},device_scale_factor=2.2,is_mobile=True,has_touch=True,service_workers='block');srv.routes(c,ev=True,evo=True);c.route('**/index.html',lambda q:q.fulfill(status=200,content_type='text/html',body=V));pg=c.new_page();pg.on('pageerror',lambda e:print(n,'JS',e))
        pg.goto('http://127.0.0.1:8765/index.html');r=run(g) if g else None
        if r and f:f(r)
        pg.evaluate("([r,k])=>{localStorage.setItem('nuzlocke-arena-v2',JSON.stringify({run:r}));localStorage.setItem('nuzlocke-arena-pantheon',JSON.stringify(k))}",[r,pan()]);pg.reload();pg.wait_for_timeout(900)
        try:
            if js=='START':pg.tap('#start');pg.wait_for_timeout(700)
            elif js:pg.evaluate("s=>window.__E(s)",js)
        except Exception as e:print(n,str(e)[:200])
        pg.wait_for_timeout(1100)
        if n[:2]=='50':
            pg.tap('.arc[data-c=Jinx]');pg.wait_for_timeout(500);print('choix au doigt',pg.get_attribute('.arc[data-c=Jinx]','aria-pressed'),pg.evaluate('[innerWidth,innerHeight]'))
        pg.screenshot(path=f'{OUT}/{n}.png');c.close()
    b.close()
