import sys,os,json,time
sys.path.insert(0,'/home/claude/nuzlol---arena/tests')
import srv
from playwright.sync_api import sync_playwright
srv.serve()
URL='http://127.0.0.1:8765/index.html';SK='nuzlocke-arena-v2'
tier=sys.argv[1];out=sys.argv[2]
INIT="window.__nzNoVidPre=1;localStorage.setItem('nuzlocke-arena-opts',JSON.stringify({sfx:false,vib:false,vs:80,amb:false}));const f=localStorage.getItem('__inv');if(f)window.__nzInv=f;"
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(service_workers='block',viewport={'width':1280,'height':720},device_scale_factor=1.5)
    srv.routes(ctx,inv=True);ctx.add_init_script(INIT)
    pg=ctx.new_page();pg.goto(URL);pg.wait_for_timeout(500)
    pg.evaluate(f"localStorage.removeItem('{SK}');localStorage.setItem('__inv',{json.dumps(tier)})");pg.reload();pg.wait_for_timeout(500)
    pg.click('#start');pg.wait_for_timeout(1500);pg.keyboard.press('Escape');pg.wait_for_timeout(3500)
    pg.screenshot(path=out)
